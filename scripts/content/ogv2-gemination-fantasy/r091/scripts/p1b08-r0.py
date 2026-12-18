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
ALLOWED_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def vline(px, w, h, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, color)


def draw_hound_balance_board():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    asphalt = PAL["asphalt"]
    red = PAL["red"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadows under grounded left end and central log pivot
    draw.rectangle([1, 15, 14, 15], fill=asphalt[1])
    draw.rectangle([2, 15, 12, 15], fill=asphalt[0])
    hline(px, w, h, 5, 13, 14, asphalt[1])
    hline(px, w, h, 5, 10, 14, asphalt[0])

    draw.rectangle([18, 15, 29, 15], fill=asphalt[1])
    draw.rectangle([20, 15, 26, 15], fill=asphalt[0])
    hline(px, w, h, 18, 31, 14, asphalt[1])
    hline(px, w, h, 19, 27, 14, asphalt[0])
    hline(px, w, h, 30, 32, 14, asphalt[2])

    # 2. Back end of round log pivot peeking behind the broad plank in 3/4 view
    hline(px, w, h, 23, 26, 2, darkwood[0])
    put(px, w, h, 22, 3, darkwood[0])
    put(px, w, h, 23, 3, darkwood[4])
    put(px, w, h, 24, 3, darkwood[3])
    put(px, w, h, 25, 3, darkwood[2])
    put(px, w, h, 26, 3, darkwood[1])
    put(px, w, h, 27, 3, darkwood[0])
    hline(px, w, h, 22, 27, 4, darkwood[1])

    # 3. Broad tilted training plank (left end grounded & red-painted, right end lifted)
    # Uniform 6px slope steps from y_back=8 at x=2..4 up to y_back=1 at x=41..45
    def y_back_at(x):
        return int(8.33 - 0.165 * (x - 2))

    # Draw main plank columns x = 2..44
    for x in range(2, 45):
        yb = y_back_at(x)
        is_red = x <= 14

        # 3/4 oblique left-edge bevel (back corner shifts +1px right relative to front)
        if x == 2:
            put(px, w, h, x, yb + 2, red[0])
            put(px, w, h, x, yb + 3, red[4])
            put(px, w, h, x, yb + 4, red[3])
            put(px, w, h, x, yb + 5, red[1])
            put(px, w, h, x, yb + 6, red[0])
            continue

        if is_red:
            # Red-painted contact zone touching the ground on the left
            put(px, w, h, x, yb, red[0])
            top_hi = red[5] if x < 12 else red[4]
            put(px, w, h, x, yb + 1, top_hi)
            # Longitudinal plank grain seam across middle of broad top surface
            put(px, w, h, x, yb + 2, red[3] if (x % 5 != 0) else red[2])
            put(px, w, h, x, yb + 3, red[4] if x < 10 else red[3])
            put(px, w, h, x, yb + 4, red[4])  # front top bevel highlight
            put(px, w, h, x, yb + 5, red[2] if x < 9 else red[1])  # front thickness
            put(px, w, h, x, yb + 6, red[0])  # bottom outline
            if x == 14:
                # Crisp painted zone boundary line
                put(px, w, h, x, yb + 1, red[3])
                put(px, w, h, x, yb + 2, red[2])
                put(px, w, h, x, yb + 3, red[2])
                put(px, w, h, x, yb + 4, red[3])
                put(px, w, h, x, yb + 5, red[1])
        else:
            # Natural cedar/wood broad plank body rising to the right
            put(px, w, h, x, yb, wood[0])
            put(px, w, h, x, yb + 1, cedar[6] if x < 36 else cedar[5])
            # Center board seam + subtle wood grain variation
            grain = cedar[3] if (x % 7 == 0) else cedar[4]
            put(px, w, h, x, yb + 2, cedar[3] if (x % 2 == 0) else cedar[4])
            put(px, w, h, x, yb + 3, grain if x > 32 else cedar[5])
            put(px, w, h, x, yb + 4, cedar[5] if x < 38 else cedar[4])  # front top ridge
            # Front edge thickness shaded darker toward lifted underside
            front_shade = wood[3] if x < 30 else wood[2]
            put(px, w, h, x, yb + 5, front_shade)
            put(px, w, h, x, yb + 6, wood[0])

    # Left-most grounded front corner cap
    put(px, w, h, 3, 8, red[0])
    put(px, w, h, 3, 9, red[0])

    # Right lifted 3/4 end-grain face (x = 45..46, y = 1..7) shaded away from top-left light
    put(px, w, h, 45, 1, wood[0])
    put(px, w, h, 45, 2, cedar[4])
    put(px, w, h, 45, 3, wood[2])
    put(px, w, h, 45, 4, wood[2])
    put(px, w, h, 45, 5, wood[1])
    put(px, w, h, 45, 6, wood[0])
    put(px, w, h, 46, 2, wood[0])
    put(px, w, h, 46, 3, wood[0])
    put(px, w, h, 46, 4, wood[0])
    put(px, w, h, 46, 5, wood[0])

    # Transverse raised paw-grip cleats running front-to-back in 3/4 oblique alignment
    for cx in (7, 12):
        for dy in range(1, 5):
            ox = cx + (1 if dy <= 2 else 0)
            yb = y_back_at(ox)
            put(px, w, h, ox, yb + dy, red[5])
            put(px, w, h, ox + 1, yb + dy, red[2])

    for cx in (19, 26, 33, 40):
        for dy in range(1, 5):
            ox = cx + (1 if dy <= 2 else 0)
            yb = y_back_at(ox)
            put(px, w, h, ox, yb + dy, cedar[6])
            put(px, w, h, ox + 1, yb + dy, wood[3])

    # 4. Steel pivot saddle bracket gripping underside of plank over the log
    put(px, w, h, 21, 9, steel[0])
    put(px, w, h, 22, 9, steel[5])
    put(px, w, h, 23, 9, steel[3])
    put(px, w, h, 24, 9, steel[0])

    # 5. Round log pivot underneath plank: bark cylinder side + 5x5 circular cut end-grain face
    # Shaded bark cylinder receding back-right under lifted half (x = 24..27, y = 9..13)
    put(px, w, h, 25, 9, darkwood[0])
    put(px, w, h, 26, 9, darkwood[0])
    put(px, w, h, 25, 10, darkwood[3])
    put(px, w, h, 26, 10, darkwood[2])
    put(px, w, h, 27, 10, darkwood[0])
    put(px, w, h, 25, 11, darkwood[2])
    put(px, w, h, 26, 11, darkwood[1])
    put(px, w, h, 27, 11, darkwood[0])
    put(px, w, h, 25, 12, darkwood[1])
    put(px, w, h, 26, 12, darkwood[1])
    put(px, w, h, 27, 12, darkwood[0])
    put(px, w, h, 25, 13, darkwood[1])
    put(px, w, h, 26, 13, darkwood[0])
    put(px, w, h, 24, 14, darkwood[0])
    put(px, w, h, 25, 14, darkwood[0])

    # Front circular cross-section of round log (x = 20..24, y = 10..14)
    hline(px, w, h, 21, 23, 10, darkwood[0])
    hline(px, w, h, 21, 23, 14, darkwood[0])
    vline(px, w, h, 20, 11, 13, darkwood[1])
    put(px, w, h, 20, 13, darkwood[0])
    vline(px, w, h, 24, 11, 13, darkwood[0])

    # Cut wood end-grain rings inside log face (x = 21..23, y = 11..13)
    put(px, w, h, 21, 11, cedar[6])
    put(px, w, h, 22, 11, cedar[5])
    put(px, w, h, 23, 11, cedar[4])
    put(px, w, h, 21, 12, cedar[5])
    put(px, w, h, 22, 12, cedar[2])  # heartwood pith center
    put(px, w, h, 23, 12, cedar[3])
    put(px, w, h, 21, 13, cedar[4])
    put(px, w, h, 22, 13, cedar[3])
    put(px, w, h, 23, 13, cedar[2])

    return img


def draw_hunters_boot_bag():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    brick = PAL["brick"]
    aka = PAL["aka"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # 1. Ground contact shadow under carryall
    hline(px, w, h, 6, 25, 30, asphalt[1])
    hline(px, w, h, 8, 23, 30, asphalt[0])
    hline(px, w, h, 4, 27, 29, asphalt[1])
    hline(px, w, h, 6, 25, 29, asphalt[0])

    # 2. Thick saddle-leather strap looped behind the two tall boots
    # Smooth arch from left D-ring (4, 17) up behind boots (y=4..6) to right D-ring (27, 17)
    strap_pts = []
    steps = 120
    p0 = (4.0, 17.5)
    p1 = (1.5, 3.0)
    p2 = (30.5, 3.0)
    p3 = (27.5, 17.5)
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        by = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        strap_pts.append((bx, by))

    strap_core = set()
    for bx, by in strap_pts:
        cx, cy = int(round(bx)), int(round(by))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    strap_core.add((cx + dx, cy + dy))

    # Outline of thick strap
    strap_outline = set()
    for sx, sy in strap_core:
        for ox, oy in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (ox, oy) not in strap_core:
                strap_outline.add((ox, oy))

    for ox, oy in strap_outline:
        put(px, w, h, ox, oy, cedar[0])

    for sx, sy in strap_core:
        # Top-left lit shading along thick strap
        top_edge = (sx, sy - 1) not in strap_core
        left_edge = (sx - 1, sy) not in strap_core
        bot_edge = (sx, sy + 1) not in strap_core
        if (top_edge or left_edge) and sx < 20:
            col = cedar[6] if (sy <= 7 and sx < 14) else cedar[5]
        elif bot_edge or sx >= 25:
            col = cedar[2]
        else:
            col = cedar[4] if sx < 21 else cedar[3]
        put(px, w, h, sx, sy, col)

    # Steel adjustment buckle on left rise of strap
    for by in range(10, 13):
        for bx in range(2, 6):
            if bx in (2, 5) or by in (10, 12):
                put(px, w, h, bx, by, steel[0] if bx == 5 or by == 12 else steel[4])
            else:
                put(px, w, h, bx, by, steel[2])
    put(px, w, h, 2, 10, steel[6])
    put(px, w, h, 3, 11, steel[5])

    # 3. Back rim and dark open cavity of the russet carryall (3/4 top-down oval opening)
    for y in range(13, 20):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.5
            ny = (y - 16.5) / 3.4
            d = nx * nx + ny * ny
            if d <= 1.05:
                if d >= 0.80:
                    put(px, w, h, x, y, brick[0])
                elif d >= 0.56:
                    put(px, w, h, x, y, brick[4] if x < 16 else brick[3])
                else:
                    put(px, w, h, x, y, darkwood[0] if y < 17 else brick[0])

    # 4. Two tall hunter's boots standing upright inside the open carryall
    # Right tall boot (x = 16..23, y = 3..18), unfolded tall shaft occluding strap behind it
    # Leather pull-loop at back-right top of tall boot
    put(px, w, h, 22, 2, darkwood[0])
    put(px, w, h, 23, 2, darkwood[0])
    put(px, w, h, 22, 3, wood[4])
    put(px, w, h, 23, 3, darkwood[0])

    for y in range(5, 19):
        # Slight calf-to-ankle contour
        x_left = 16
        x_right = 23 if y <= 14 else 22
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                col = darkwood[0]
            elif x == x_left + 1:
                col = wood[4]
            elif x == x_left + 2:
                col = wood[5] if y <= 14 else wood[4]
            elif x <= x_left + 4:
                col = wood[3]
            elif x == x_right - 1:
                col = wood[1]
            else:
                col = wood[2]
            put(px, w, h, x, y, col)

    # Stitched upper cuff seam on right tall boot
    for x in range(17, 23):
        put(px, w, h, x, 8, wood[1] if x % 2 == 1 else wood[4])

    # 3/4 oval opening at top of right tall boot (y = 3..6, x = 16..23)
    hline(px, w, h, 17, 22, 3, darkwood[0])
    put(px, w, h, 16, 4, darkwood[0])
    put(px, w, h, 17, 4, cream[4])
    hline(px, w, h, 18, 21, 4, darkwood[0])
    put(px, w, h, 22, 4, cream[2])
    put(px, w, h, 23, 4, darkwood[0])

    put(px, w, h, 16, 5, darkwood[0])
    put(px, w, h, 17, 5, cream[5])
    hline(px, w, h, 18, 21, 5, darkwood[1])
    put(px, w, h, 22, 5, cream[3])
    put(px, w, h, 23, 5, darkwood[0])

    hline(px, w, h, 17, 19, 6, wood[5])
    hline(px, w, h, 20, 21, 6, wood[4])
    put(px, w, h, 22, 6, wood[2])

    # Left tall boot shaft inside carryall (x = 7..15, y = 9..18)
    for y in range(10, 19):
        for x in range(8, 16):
            if x == 8 or x == 15:
                col = darkwood[0]
            elif x == 9:
                col = wood[5]
            elif x == 10:
                col = wood[4]
            elif x <= 12:
                col = wood[3]
            else:
                col = wood[1] if x == 14 else wood[2]
            put(px, w, h, x, y, col)

    # 3/4 oval opening at top fold of left boot (y = 8..10, x = 7..15)
    hline(px, w, h, 8, 14, 8, cream[0])
    put(px, w, h, 7, 9, cream[0])
    put(px, w, h, 8, 9, cream[5])
    hline(px, w, h, 9, 13, 9, darkwood[0])
    put(px, w, h, 14, 9, cream[3])
    put(px, w, h, 15, 9, cream[0])

    put(px, w, h, 7, 10, cream[0])
    put(px, w, h, 8, 10, cream[6])
    hline(px, w, h, 9, 13, 10, darkwood[1])
    put(px, w, h, 14, 10, cream[3])
    put(px, w, h, 15, 10, cream[0])

    # 5. Front body and rolled front rim of the open russet carryall (x = 4..27, y = 16..28)
    for x in range(4, 28):
        nx = (x - 15.5) / 11.5
        rim_y = int(round(16.3 + 2.2 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
        bot_y = 28 if (5 < x < 26) else (27 if (4 < x < 27) else 26)

        if x == 4 or x == 27:
            vline(px, w, h, x, 16, bot_y, brick[0])
            continue

        # Top edge of front bag rim separating boots inside from exterior front wall
        put(px, w, h, x, rim_y, brick[0])
        # Lit rolled russet lip along open mouth
        lip_col = brick[6] if x < 12 else (brick[5] if x < 20 else brick[3])
        put(px, w, h, x, rim_y + 1, lip_col)

        for y in range(rim_y + 2, bot_y + 1):
            if y == bot_y:
                put(px, w, h, x, y, brick[0])
            elif y >= bot_y - 2:
                # Reinforced dark leather base trim along bottom of carryall
                if y == bot_y - 2 and x < 19:
                    put(px, w, h, x, y, aka[2])
                else:
                    put(px, w, h, x, y, darkwood[3] if x < 12 else (darkwood[2] if x < 21 else darkwood[1]))
            else:
                # Plump russet bag body shaded with top-left light
                if x < 8:
                    col = brick[5]
                elif x < 16:
                    col = brick[4]
                elif x < 22:
                    col = brick[3]
                elif x < 25:
                    col = brick[2]
                else:
                    col = brick[1]
                put(px, w, h, x, y, col)

    # Vertical stitched russet webbing bands + steel rivets on front of carryall
    for sx in (8, 22):
        for y in range(20, 27):
            put(px, w, h, sx, y, aka[1] if sx > 15 else aka[2])
            put(px, w, h, sx + 1, y, aka[3] if (y % 2 == 0) else aka[4])
        put(px, w, h, sx, 20, steel[4])
        put(px, w, h, sx + 1, 20, steel[1])

    # Side steel D-rings anchoring the looped strap to left & right gussets
    for rx in (3, 4):
        put(px, w, h, rx, 17, steel[5] if rx == 3 else steel[2])
        put(px, w, h, rx, 18, steel[0])
    for rx in (27, 28):
        put(px, w, h, rx, 17, steel[3] if rx == 27 else steel[1])
        put(px, w, h, rx, 18, steel[0])

    # 6. Left boot's wide cuff folded out over the front (x = 6..15, y = 11..20)
    # Overlaps the front rim of the carryall and casts a crisp 1px drop shadow onto the bag
    hline(px, w, h, 7, 14, 21, brick[1])
    put(px, w, h, 10, 20, brick[1])
    put(px, w, h, 11, 20, brick[1])

    for y in range(11, 21):
        for x in range(6, 16):
            # Rounded cuff corners & central V-split notch at bottom (x=10..11, y=18..20)
            if y == 11 and (x == 6 or x == 15):
                continue
            if y == 20 and (x <= 7 or x >= 14 or x in (10, 11)):
                continue
            if y == 19 and x in (10, 11):
                put(px, w, h, x, y, cream[0])
                continue
            if y == 18 and x == 11:
                put(px, w, h, x, y, cream[1])
                continue

            is_border = (
                x == 6
                or x == 15
                or (y == 11 and (x == 7 or x == 14))
                or (y == 20)
                or (y == 19 and (x == 7 or x == 14))
            )
            if is_border:
                put(px, w, h, x, y, cream[0])
            else:
                if y == 11:
                    col = cream[6] if x < 12 else cream[5]
                elif x <= 8:
                    col = cream[6] if y <= 15 else cream[5]
                elif x <= 11:
                    col = cream[5] if y <= 16 else cream[4]
                elif x <= 13:
                    col = cream[4] if y <= 15 else cream[3]
                else:
                    col = cream[2]
                put(px, w, h, x, y, col)

    # Small brass/leather cuff tab detail at upper fold
    put(px, w, h, 11, 13, cedar[4])
    put(px, w, h, 11, 14, cedar[2])

    return img


def draw_birch_drawers():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]

    def arc_val(x, half_w):
        u = (x - 15.5) / half_w
        if abs(u) >= 1.0:
            return 0.0
        return math.sqrt(max(0.0, 1.0 - u * u))

    # 1. Soft semicircular contact shadow pool on floor under half-round cabinet
    for x in range(3, 29):
        a = arc_val(x, 13.0)
        y_sh_top = int(round(33.0 + 6.0 * a))
        y_sh_bot = int(round(35.0 + 10.5 * a))
        for y in range(y_sh_top, y_sh_bot + 1):
            is_fringe = (y == y_sh_bot) or (x in (3, 28))
            put(px, w, h, x, y, asphalt[1] if is_fringe else asphalt[0])

    # 2. Four short tapered birch feet (2 back against wall, 2 under curved front)
    legs = [
        (3, 5, 30, 35, True),
        (26, 28, 30, 35, False),
        (8, 10, 38, 44, True),
        (21, 23, 38, 44, False),
    ]
    for x0, x1, y0, y1, is_left in legs:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == y1:
                    put(px, w, h, x, y, cream[0])
                else:
                    put(px, w, h, x, y, cream[4] if is_left else cream[2])

    # 3. Half-cylindrical birch cabinet body (x = 3..28)
    y_body_top = {}
    y_body_bot = {}
    drum_h = 23

    for x in range(3, 29):
        a = arc_val(x, 12.8)
        yt = int(round(7.0 + 11.0 * a))
        yb = yt + drum_h
        y_body_top[x] = yt
        y_body_bot[x] = yb

        # Cylindrical birch shading (top-left light: left-front brightest, right side darker)
        if x in (3, 28):
            vline(px, w, h, x, yt, yb, cream[0])
            continue
        elif x <= 6:
            base_s = 4
        elif x <= 12:
            base_s = 5
        elif x <= 17:
            base_s = 4
        elif x <= 21:
            base_s = 3
        elif x <= 24:
            base_s = 2
        else:
            base_s = 1

        for y in range(yt, yb + 1):
            dy = y - yt
            if dy == 0:
                col = cream[1] if x < 21 else cream[0]
            elif y == yb:
                col = cream[0]
            elif y == yb - 1:
                col = cream[max(1, base_s - 1)]
            else:
                # Subtle birch lenticel/grain fleck
                if (x + y * 3) % 19 == 0 and 6 < x < 24:
                    col = cream[max(1, base_s - 1)]
                else:
                    col = cream[base_s]
            put(px, w, h, x, y, col)

        # Curved drawer tiers inset between 3px side pilasters (x = 6..25)
        if 6 <= x <= 25:
            # Tier 1: Top closed curved drawer (dy = 1..6)
            if x in (6, 25):
                vline(px, w, h, x, yt + 1, yt + 6, cream[1] if x == 6 else cream[0])
            else:
                put(px, w, h, x, yt + 1, cream[1])
                put(px, w, h, x, yt + 2, cream[min(6, base_s + 1)])
                put(px, w, h, x, yt + 6, cream[0] if x > 18 else cream[1])

            # Tier 2: Dark recessed open drawer cavity inside cabinet (dy = 8..13)
            for dy in range(8, 14):
                put(px, w, h, x, yt + dy, darkwood[0] if dy <= 10 else darkwood[1])

            # Tier 3: Bottom closed curved drawer (dy = 15..20)
            if x in (6, 25):
                vline(px, w, h, x, yt + 15, yt + 20, cream[1] if x == 6 else cream[0])
            else:
                put(px, w, h, x, yt + 15, cream[1])
                put(px, w, h, x, yt + 20, cream[0] if x > 18 else cream[1])

    # Top closed drawer center pull knob
    yt_mid = y_body_top[15]
    put(px, w, h, 15, yt_mid + 3, steel[5])
    put(px, w, h, 16, yt_mid + 3, steel[2])
    put(px, w, h, 15, yt_mid + 4, steel[2])
    put(px, w, h, 16, yt_mid + 4, steel[0])

    # Bottom closed drawer center pull knob (peeking below open drawer)
    put(px, w, h, 15, yt_mid + 18, steel[3])
    put(px, w, h, 16, yt_mid + 18, steel[0])

    # 4. Pale semicircular birch tabletop standing flat against the back wall (x = 2..29)
    # Dead-straight horizontal back edge at y = 3
    hline(px, w, h, 2, 29, 3, cream[0])

    y_rim = {}
    for x in range(2, 30):
        a = arc_val(x, 13.8)
        yr = int(round(5.0 + 11.0 * a))
        y_rim[x] = yr

    for x in range(2, 30):
        yr = y_rim[x]
        if x in (2, 29):
            vline(px, w, h, x, 3, yr + 2, cream[0])
            continue

        # Straight back highlight just inside wall outline
        put(px, w, h, x, 4, cream[6] if x < 23 else cream[5])

        # Pale semicircular top plane (y = 5 .. yr - 1)
        for y in range(5, yr):
            # Top-left bright sheen + delicate horizontal pale birch grain lines
            dist_tl = ((x - 10.0) / 7.5) ** 2 + ((y - 7.5) / 4.5) ** 2
            if dist_tl < 1.0:
                col = cream[6]
            elif x >= 25:
                col = cream[4]
            else:
                col = cream[5]

            # Fine horizontal birch grain streaks
            if (y in (7, 10, 13)) and ((x + y * 2) % 7 in (0, 1, 2)) and 4 < x < 26:
                col = cream[4] if col == cream[5] else cream[5]
            put(px, w, h, x, y, col)

        # Curved front bullnose bevel + 2px overhanging tabletop thickness
        if x < 15:
            bevel_c, edge_c = cream[6], cream[4]
        elif x < 22:
            bevel_c, edge_c = cream[5], cream[3]
        else:
            bevel_c, edge_c = cream[4], cream[2]

        put(px, w, h, x, yr, bevel_c)
        put(px, w, h, x, yr + 1, edge_c)
        put(px, w, h, x, yr + 2, cream[0])

        # Clean continuous outline along steep left/right arc steps of tabletop
        prev_yr = y_rim[x - 1]
        next_yr = y_rim[x + 1]
        if yr > prev_yr + 1:
            vline(px, w, h, x - 1, prev_yr + 2, yr + 1, cream[0])
        if yr > next_yr + 1:
            vline(px, w, h, x + 1, next_yr + 2, yr + 1, cream[0])

    # 5. One curved drawer (middle tier, x = 6..25) pulled forward 6px like a shallow scoop
    pull = 6
    scoop_h = 5
    y_slot = {}
    y_scoop_rim = {}
    y_scoop_bot = {}
    for x in range(6, 26):
        ys = y_body_top[x] + 8
        yr = ys + pull
        yb = yr + scoop_h
        y_slot[x] = ys
        y_scoop_rim[x] = yr
        y_scoop_bot[x] = yb

    # Drop shadow cast by overhanging pulled-out scoop onto closed bottom drawer
    for x in range(7, 25):
        yb = y_scoop_bot[x]
        for sdy in (1, 2):
            if yb + sdy < y_body_bot[x]:
                put(px, w, h, x, yb + sdy, cream[0] if sdy == 1 else cream[1])

    # Open shallow scoop interior (crescent floor + inner side walls)
    for x in range(6, 26):
        ys = y_slot[x]
        yr = y_scoop_rim[x]
        yb = y_scoop_bot[x]

        if x == 6:
            # Left straight drawer side rail protruding forward from cylinder
            vline(px, w, h, 6, ys, yb, cream[0])
            vline(px, w, h, 7, ys, yr, cream[5])
            continue
        if x == 25:
            # Right straight drawer side rail protruding forward from cylinder
            vline(px, w, h, 24, ys, yr, cream[4])
            vline(px, w, h, 25, ys, yb, cream[0])
            continue

        # Inside scoop basin (y = ys .. yr - 1)
        for y in range(ys, yr):
            depth_y = y - ys
            if x == 7:
                col = cream[5] if depth_y == 0 else cream[1]  # inner left wall in shadow
            elif x == 8:
                col = cream[1] if depth_y <= 2 else cream[2]
            elif x == 23:
                col = cream[4] if depth_y <= 1 else cream[5]  # inner right wall catching top-left light
            elif x == 24:
                col = cream[4]
            else:
                # Concave shallow scoop floor emerging from dark cabinet slot
                if depth_y == 0:
                    col = darkwood[1]
                elif depth_y == 1:
                    col = cream[1]
                elif y == yr - 1:
                    col = cream[2] if x < 14 else cream[3]
                else:
                    col = cream[2] if x < 11 else (cream[3] if x < 17 else cream[4])
            put(px, w, h, x, y, col)

        # Curved front top lip of the shallow scoop
        lip_c = cream[6] if x < 18 else (cream[5] if x < 23 else cream[4])
        put(px, w, h, x, yr, lip_c)

        # Curved front outer face of the pulled-out scoop drawer
        if x <= 8:
            face_c = cream[4]
        elif x <= 14:
            face_c = cream[5]
        elif x <= 19:
            face_c = cream[4]
        elif x <= 22:
            face_c = cream[3]
        else:
            face_c = cream[2] if x == 23 else cream[1]

        for y in range(yr + 1, yb):
            put(px, w, h, x, y, face_c)
        put(px, w, h, x, yb, cream[0])

    # Crisp front hardware pull on the curved scoop drawer
    sr_mid = y_scoop_rim[15]
    put(px, w, h, 14, sr_mid + 2, steel[4])
    put(px, w, h, 15, sr_mid + 2, steel[6])
    put(px, w, h, 16, sr_mid + 2, steel[3])
    put(px, w, h, 17, sr_mid + 2, steel[0])
    put(px, w, h, 15, sr_mid + 3, steel[1])
    put(px, w, h, 16, sr_mid + 3, steel[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hound-balance-board", (48, 16), draw_hound_balance_board()),
        ("fa-hunters-boot-bag", (32, 32), draw_hunters_boot_bag()),
        ("fa-birch-drawers", (32, 48), draw_birch_drawers()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()