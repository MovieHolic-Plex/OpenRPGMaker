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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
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
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in locked palette"
                )


def draw_paddle_handle(img, x0, y0, x1, y1, ramp, cast_shadow_on_wood=False):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Normal pointing toward top-left for lighting
    nx, ny = -uy, ux
    if nx + ny > 0:
        nx, ny = -nx, -ny

    px = img.load()
    w, h = img.size
    wood_set = set(PAL["wood"])

    min_x = max(0, int(min(x0, x1) - 4))
    max_x = min(w - 1, int(max(x0, x1) + 4))
    min_y = max(0, int(min(y0, y1) - 4))
    max_y = min(h - 1, int(max(y0, y1) + 4))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            vx = (x + 0.5) - x0
            vy = (y + 0.5) - y0
            t = vx * ux + vy * uy
            t_clamped = max(0.0, min(length, t))
            cx = x0 + t_clamped * ux
            cy = y0 + t_clamped * uy
            dist = math.hypot((x + 0.5) - cx, (y + 0.5) - cy)
            signed_n = ((x + 0.5) - cx) * nx + ((y + 0.5) - cy) * ny

            if cast_shadow_on_wood and 1.55 < dist <= 2.45 and signed_n < -0.2:
                if px[x, y] in wood_set and px[x, y] != PAL["wood"][0]:
                    put(img, x, y, PAL["wood"][1])

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            vx = (x + 0.5) - x0
            vy = (y + 0.5) - y0
            t = vx * ux + vy * uy
            t_clamped = max(0.0, min(length, t))
            cx = x0 + t_clamped * ux
            cy = y0 + t_clamped * uy
            dist = math.hypot((x + 0.5) - cx, (y + 0.5) - cy)
            signed_n = ((x + 0.5) - cx) * nx + ((y + 0.5) - cy) * ny

            if dist <= 1.68:
                if dist > 1.02 or t < -0.25 or t > length + 0.25:
                    put(img, x, y, ramp[0])
                else:
                    if signed_n >= 0.25:
                        put(img, x, y, ramp[5])
                    elif signed_n >= -0.22:
                        put(img, x, y, ramp[4])
                    else:
                        put(img, x, y, ramp[2])


def build_signal_paddle_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    red = PAL["red"]
    steel = PAL["steel"]

    # 1. Opaque soft contact shadow beneath low oak block
    hline(img, 5, 27, 29, ink[1])
    hline(img, 6, 26, 29, ink[0])
    hline(img, 5, 27, 30, ink[1])
    hline(img, 7, 25, 30, ink[0])
    put(img, 28, 29, ink[1])

    # 2. Low oak block (3/4 top-down: top plane y=19..23, front face y=24..29)
    # Top plane
    hline(img, 6, 25, 19, wood[0])
    for y in range(20, 24):
        x_left = 5 if y == 20 else 4
        x_right = 26 if y == 20 else 27
        put(img, x_left, y, wood[0])
        put(img, x_right, y, wood[0])
        for x in range(x_left + 1, x_right):
            if y == 23:
                # Lit front bevel edge of top plane
                col = wood[6] if x < 17 else (wood[5] if x < 23 else wood[4])
            else:
                col = wood[5] if x < 15 else (wood[4] if x < 23 else wood[3])
            put(img, x, y, col)

    # Oak top plane wood grain & back cradle slot groove
    hline(img, 7, 11, 21, wood[6])
    hline(img, 19, 23, 21, wood[3])
    hline(img, 11, 20, 20, wood[3])
    hline(img, 12, 19, 21, wood[2])

    # Front face of oak block (y=24..29)
    for y in range(24, 29):
        put(img, 4, y, wood[0])
        put(img, 27, y, wood[0])
        for x in range(5, 27):
            if y == 28:
                col = wood[2] if x < 18 else wood[1]
            elif x < 15:
                col = wood[3]
            elif x < 22:
                col = wood[2]
            else:
                col = wood[1]
            put(img, x, y, col)
    hline(img, 5, 26, 29, wood[0])

    # Oak front grain planks
    hline(img, 7, 12, 25, wood[4])
    hline(img, 8, 14, 26, wood[2])
    hline(img, 16, 21, 25, wood[3])
    hline(img, 15, 22, 27, wood[1])

    # Iron corner straps on oak block edges (x=5..6 and x=25..26)
    for sx in (5, 25):
        vline(img, sx, 20, 28, steel[2] if sx == 5 else steel[1])
        vline(img, sx + 1, 20, 28, steel[0])
        put(img, sx, 23, steel[5] if sx == 5 else steel[3])
        put(img, sx, 24, steel[4] if sx == 5 else steel[2])
        put(img, sx, 26, steel[4] if sx == 5 else steel[3])

    # 3. Paddle 1 (Back of crossing): Square white paddle on left + diagonal handle across front-right
    draw_paddle_handle(img, 11.4, 11.6, 23.1, 27.6, cedar, cast_shadow_on_wood=True)

    # Broad square white paddle head (tilted ~27 deg to match handle, exact 90-deg corners, 3/4 rim)
    cx_w, cy_w = 8.9, 7.3
    ang = math.radians(-27.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def in_sq(px_x, px_y, ox=0.0, oy=0.0, half=4.85):
        dx = px_x - (cx_w + ox)
        dy = px_y - (cy_w + oy)
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        return abs(u) <= half and abs(v) <= half, u, v

    for y in range(0, 16):
        for x in range(0, 18):
            xf, yf = x + 0.5, y + 0.5
            front_in, u, v = in_sq(xf, yf, 0.0, 0.0, 4.75)
            back_in, _, _ = in_sq(xf, yf, 0.85, 0.75, 4.75)
            out_front, _, _ = in_sq(xf, yf, 0.0, 0.0, 5.65)
            out_back, _, _ = in_sq(xf, yf, 0.85, 0.75, 5.65)

            if front_in:
                m = max(abs(u), abs(v))
                if u < -3.4 or v < -3.4:
                    col = white[6]
                elif 2.45 <= m <= 3.15:
                    # Subtle recessed signal panel bevel
                    col = white[3] if (u + v < 0) else white[6]
                else:
                    shade = u * 0.6 + v * 0.8
                    if shade < -1.2:
                        col = white[6]
                    elif shade < 1.6:
                        col = white[5]
                    else:
                        col = white[4]
                put(img, x, y, col)
            elif back_in:
                # 3/4 thickness edge of the white board
                put(img, x, y, white[2] if (x + y < 18) else white[1])
            elif out_front or out_back:
                put(img, x, y, white[0])

    # Steel neck ferrule on white paddle
    for y in range(11, 14):
        for x in range(10, 14):
            d = math.hypot((x + 0.5) - 12.0, (y + 0.5) - 12.4)
            if d <= 1.75:
                if d > 1.15:
                    put(img, x, y, steel[0])
                elif x <= 11:
                    put(img, x, y, steel[5])
                else:
                    put(img, x, y, steel[3])

    # 4. Drop shadow on Handle 1 right around crossing (15.5, 17.0) before drawing Handle 2
    put(img, 16, 18, cedar[1])
    put(img, 17, 18, cedar[2])

    # 5. Paddle 2 (Front of crossing): Round red paddle on right + diagonal handle across front-left
    draw_paddle_handle(img, 19.6, 11.6, 7.9, 27.6, cedar, cast_shadow_on_wood=True)

    # Broad round red paddle head (3/4 circular disc + rim thickness)
    cx_r, cy_r = 22.4, 7.2
    cx_rb, cy_rb = 23.2, 7.9
    for y in range(0, 16):
        for x in range(15, 31):
            xf, yf = x + 0.5, y + 0.5
            df = math.hypot(xf - cx_r, yf - cy_r)
            db = math.hypot(xf - cx_rb, yf - cy_rb)
            if df <= 4.95:
                # Top-left lighting + crisp inner signal ring bevel
                light = (xf - cx_r) * 0.7 + (yf - cy_r) * 0.7
                if 2.75 <= df <= 3.45:
                    col = red[2] if light < 0 else red[4]
                elif light < -2.3:
                    col = red[5]
                elif light < -0.8:
                    col = red[4]
                elif light < 2.2:
                    col = red[3]
                else:
                    col = red[2]
                put(img, x, y, col)
            elif db <= 4.95:
                put(img, x, y, red[1])
            elif df <= 5.9 or db <= 5.9:
                put(img, x, y, red[0])

    # Steel neck ferrule on red paddle
    for y in range(11, 14):
        for x in range(18, 22):
            d = math.hypot((x + 0.5) - 19.2, (y + 0.5) - 12.4)
            if d <= 1.75:
                if d > 1.15:
                    put(img, x, y, steel[0])
                elif x <= 19:
                    put(img, x, y, steel[5])
                else:
                    put(img, x, y, steel[3])

    # 6. Two forged steel U-brackets on front of oak block holding both handles across the front
    # Left handle bracket around (10, 25)
    rect(img, 8, 24, 11, 26, steel[0])
    put(img, 9, 24, steel[5])
    put(img, 10, 25, steel[4])
    put(img, 9, 25, steel[3])
    # Right handle bracket around (21, 25)
    rect(img, 20, 24, 23, 26, steel[0])
    put(img, 21, 24, steel[5])
    put(img, 21, 25, steel[4])
    put(img, 22, 25, steel[2])

    return img


def build_rolled_boat_cover():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # Contour tables for boat cover (pointed stiff bow on left x=2..16, hollow middle x=16..31)
    def y_top_fn(x):
        if x <= 2:
            return 15
        if x <= 15:
            t = (x - 2) / 13.0
            return int(round(15 - 8.2 * (t ** 0.68)))
        # Slight slumped dip across hollow middle, rising to meet broad stern roll
        t = (x - 15) / 16.0
        dip = 1.3 * math.sin(math.pi * t)
        return int(round(7.0 + dip - 2.0 * (t ** 1.4)))

    def y_bot_fn(x):
        if x <= 2:
            return 15
        if x <= 15:
            t = (x - 2) / 13.0
            return int(round(15 + 9.2 * (t ** 0.72)))
        t = (x - 15) / 16.0
        return int(round(24.0 + 3.2 * (t ** 0.8)))

    # 1. Soft opaque ground contact shadow under boat cover footprint
    for x in range(3, 45):
        if x <= 31:
            yb = y_bot_fn(x)
        else:
            yb = int(round(27.5 - 0.25 * max(0, x - 39) ** 1.3))
        put(img, x, yb + 1, ink[0])
        put(img, x, yb + 2, ink[1])
        if x >= 32:
            put(img, x + 1, yb + 1, ink[1])
    put(img, 3, 17, ink[1])
    put(img, 45, 25, ink[1])
    put(img, 45, 26, ink[1])

    # 2. Blue canvas body: stiff pointed bow (x=2..16) + hollow slumped middle (x=15..31)
    for x in range(2, 32):
        yt = y_top_fn(x)
        yb = y_bot_fn(x)
        if x == 2:
            put(img, 2, 15, blue[0])
            continue
        if x == 3:
            put(img, 3, 14, blue[0])
            put(img, 3, 15, blue[4])
            put(img, 3, 16, blue[0])
            continue

        put(img, x, yt, blue[0])
        put(img, x, yb, blue[0])

        # Stiff bow hood boundary curves inward around x=14..16
        bow_arch_x = 16.2 - 0.08 * ((14 - ((yt + yb) * 0.5)) ** 2)

        if x <= 15:
            # Stiff pointed bow with crisp spine ridge seam
            y_ridge = int(round(15.0 - (x - 3) * (4.2 / 12.0)))
            for y in range(yt + 1, yb):
                if y < y_ridge:
                    # Top-left lit stiff upper bow facet
                    col = blue[4] if (y > yt + 1 or x < 11) else blue[3]
                    if y == y_ridge - 1 and x >= 6:
                        col = blue[5]
                elif y == y_ridge:
                    # Stiff central ridge highlight
                    col = blue[5] if x <= 13 else blue[4]
                else:
                    # Front-facing stiff bow wall & reinforced grommeted hem
                    if y >= yb - 2:
                        col = blue[1]
                    elif y == yb - 3:
                        col = blue[2]
                    else:
                        col = blue[3] if x < 10 else blue[2]
                    # Tailored diagonal dart seam on bow hood
                    if x - (y - y_ridge) == 8 and y < yb - 2:
                        col = blue[1]
                    elif x - (y - y_ridge) == 9 and y < yb - 2:
                        col = blue[4]
                put(img, x, y, col)
        else:
            # Hollow sunken middle (x=16..31)
            y_front_rim = yb - 5 if x < 24 else yb - 6
            y_hollow_top = yt + 3
            y_hollow_mid = (y_hollow_top + y_front_rim) // 2

            for y in range(yt + 1, yb):
                if y == yt + 1:
                    # Raised back gunwale rim top highlight
                    col = blue[4] if x < 27 else blue[3]
                elif y == yt + 2:
                    col = blue[3] if x < 25 else blue[2]
                elif y < y_front_rim:
                    # Deep hollow concave interior!
                    # Under stiff bow overhang (x=16..18) and stern roll shadow (x=29..31)
                    bow_cave = (x == 16 and 10 <= y <= 19) or (x == 17 and 11 <= y <= 18)
                    roll_shadow = x >= 29
                    if bow_cave:
                        col = blue[0] if x == 16 else blue[1]
                    elif roll_shadow:
                        col = blue[0] if x == 30 else blue[1]
                    else:
                        # Inverted cavity lighting: upper wall faces down-right (dark),
                        # lower floor/slope climbs up toward front rim (catches top-left light)
                        fold_wave = math.sin((x - 17) * 0.75 + (y - 11) * 0.35)
                        if y <= y_hollow_mid:
                            col = blue[0] if (y == yt + 3 and x < 26) else blue[1]
                            if fold_wave > 0.65 and y == y_hollow_mid:
                                col = blue[2]
                        else:
                            col = blue[3] if (y >= y_front_rim - 2 and fold_wave > -0.2) else blue[2]
                            if fold_wave < -0.65:
                                col = blue[1]
                elif y == y_front_rim:
                    # Raised front gunwale rim catching top-left light
                    col = blue[4] if x < 28 else blue[3]
                elif y == y_front_rim + 1:
                    col = blue[3] if x < 25 else blue[2]
                else:
                    # Front side skirt resting on ground
                    if y >= yb - 2:
                        col = blue[1]
                    else:
                        col = blue[2] if ((x + y) % 5 != 0) else blue[1]
                put(img, x, y, col)

    # Crisp arch edge where stiff bow canopy overhangs the collapsed hollow interior
    for y in range(9, 20):
        ax = 15 if (y < 11 or y > 17) else 16
        if y == 11 or y == 12:
            put(img, ax - 1, y, blue[4])
        put(img, ax, y, blue[1] if y > 13 else blue[2])

    # Metal grommets along bottom hem of blue canvas skirt
    for gx, gy in ((6, 18), (11, 21), (16, 22), (22, 24), (27, 25)):
        put(img, gx, gy, steel[4])
        put(img, gx + 1, gy, steel[1])

    # 3. Trailing dark hollow gap & corner hem peeking out behind rolled-back stern (x=41..45)
    for y in range(15, 25):
        for x in range(41, 46):
            if (x - 42.0) ** 2 / 3.2 ** 2 + (y - 20.0) ** 2 / 4.8 ** 2 <= 1.0:
                if x == 45 or y == 15 or y == 24:
                    put(img, x, y, blue[0])
                elif y >= 22:
                    put(img, x, y, blue[2] if x < 44 else blue[1])
                else:
                    put(img, x, y, blue[0] if x < 43 else blue[1])
    put(img, 43, 23, steel[3])

    # 4. Turnover blue canvas cuff at base of stern roll (x=29..32, y=5..25)
    for y in range(5, 25):
        cx_cuff = 29 + int(round((y - 5) * 0.12))
        put(img, cx_cuff - 1, y, blue[0])
        put(img, cx_cuff, y, blue[3] if y < 18 else blue[2])
        put(img, cx_cuff + 1, y, blue[4] if y < 16 else blue[3])

    # 5. Broad rolled-back stern cylinder exposing thick cream canvas lining (x=30..44, y=4..28)
    for y in range(4, 25):
        t = (y - 6.0) / 17.5
        cx = 35.6 + t * 2.8
        rx = 5.35
        for x in range(29, 46):
            xf, yf = x + 0.5, y + 0.5
            if y < 7:
                # Rounded top dome of roll
                in_roll = ((xf - 35.6) / 5.25) ** 2 + ((yf - 7.0) / 2.9) ** 2 <= 1.0
                out_roll = ((xf - 35.6) / 6.15) ** 2 + ((yf - 7.0) / 3.8) ** 2 <= 1.0
            else:
                in_roll = abs(xf - cx) <= rx
                out_roll = abs(xf - cx) <= rx + 0.95

            if in_roll:
                u = (xf - cx) / rx  # -1.0 (left/lit) to +1.0 (right/shaded)
                if u < -0.78:
                    col = cream[4]
                elif u < -0.42:
                    col = cream[6] if (y < 17 and u > -0.66) else cream[5]
                elif u < 0.05:
                    col = cream[4]
                elif u < 0.45:
                    col = cream[3]
                elif u < 0.78:
                    col = cream[2]
                else:
                    col = cream[1]

                # Transverse woven lining roll creases & longitudinal overlap seam
                crease_y = int(round(1.2 * math.cos(u * 1.3)))
                if (y - crease_y) in (9, 15) and -0.75 < u < 0.8:
                    col = cream[3] if u < 0 else cream[2]
                elif abs(u - 0.32) < 0.09 and 7 <= y <= 20:
                    col = cream[2]
                put(img, x, y, col)
            elif out_roll and y <= 23:
                put(img, x, y, cream[0])

    # 6. 3/4 spiral end-cap at front bottom end of the stern roll (center ~(38.4, 24.0))
    ecx, ecy = 38.4, 24.0
    erx, ery = 5.4, 3.5
    for y in range(19, 29):
        for x in range(31, 46):
            dx = (x + 0.5 - ecx) / erx
            dy = (y + 0.5 - ecy) / ery
            r = math.hypot(dx, dy)
            if r <= 0.98:
                theta = math.atan2(dy, dx)
                # Spiral wave alternating thick cream lining and thin blue exterior layer
                spiral = (r * 2.35 + (theta + math.pi) / (2.0 * math.pi)) % 1.0
                if r < 0.24:
                    col = blue[1]
                elif spiral < 0.30:
                    col = blue[2] if dx < 0 else blue[1]
                elif spiral < 0.44:
                    col = cream[2]
                else:
                    col = cream[5] if (dx + dy < -0.15) else (cream[4] if dx < 0.35 else cream[3])
                put(img, x, y, col)
            elif r <= 1.18:
                put(img, x, y, blue[0] if y >= 25 else cream[0])

    return img


def build_porters_shoulder_pad():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]

    # 1. Contact shadow under flat horseshoe & inside back arch of deep neck opening
    hline(img, 11, 20, 8, ink[1])
    hline(img, 12, 19, 8, ink[0])
    # Under left & right blunt forward ends (y=15) and outer lower edges
    hline(img, 3, 10, 15, ink[1])
    hline(img, 4, 9, 15, ink[0])
    hline(img, 21, 28, 15, ink[1])
    hline(img, 22, 27, 15, ink[0])
    put(img, 2, 14, ink[1])
    put(img, 11, 14, ink[1])
    put(img, 20, 14, ink[1])
    put(img, 29, 14, ink[1])
    vline(img, 30, 8, 13, ink[1])

    # 2. Ochre canvas thick horseshoe base
    # Back bridge inner 3D wall (visible inside neck opening at y=5..7, x=11..20)
    for x in range(11, 21):
        put(img, x, 5, yellow[2] if x < 16 else yellow[3])
        put(img, x, 6, yellow[1] if x < 16 else yellow[2])
        put(img, x, 7, yellow[0])

    # Outer horseshoe arms (Left arm x=2..11, Right arm x=20..29, y=3..14)
    # Center x=12..19 for y=9..15 stays 100% transparent (deep neck opening!)
    for y in range(3, 15):
        if y == 3:
            spans = [(4, 12), (19, 27)]
        elif y == 4:
            spans = [(3, 12), (19, 28)]
        elif y in (5, 6):
            spans = [(2, 11), (20, 29)]
        else:
            spans = [(2, 11), (20, 29)]

        for arm_idx, (xl, xr) in enumerate(spans):
            for x in range(xl, xr + 1):
                # Outlines
                is_outer_edge = (x == xl) or (x == xr and y >= 7) or (x == xl and y >= 5)
                is_inner_neck_edge = (arm_idx == 0 and x == 11 and y >= 7) or (
                    arm_idx == 1 and x == 20 and y >= 7
                )
                if y == 14:
                    if x in (2, 11, 20, 29):
                        continue
                    put(img, x, y, yellow[0])
                    continue

                if x == xl or (arm_idx == 1 and x == xr) or is_inner_neck_edge:
                    put(img, x, y, yellow[0])
                    continue

                # Top plane of forward arms (y=3..9)
                if y <= 9:
                    if arm_idx == 0:
                        # Left arm top plane (strongly lit on left/center)
                        if x <= 5:
                            col = yellow[5] if y in (7, 8) else yellow[4]
                        elif x <= 8:
                            col = yellow[4]
                        else:
                            col = yellow[3]
                    else:
                        # Right arm top plane (inner-left faces top-left light, outer-right shaded)
                        if x <= 23:
                            col = yellow[4]
                        elif x <= 26:
                            col = yellow[3]
                        else:
                            col = yellow[2]
                    put(img, x, y, col)
                elif y == 10:
                    # Blunt front piping / top bevel lip of the two padded ends
                    if arm_idx == 0:
                        col = yellow[5] if x <= 6 else (yellow[4] if x <= 8 else yellow[3])
                    else:
                        col = yellow[4] if x <= 24 else (yellow[3] if x <= 26 else yellow[2])
                    put(img, x, y, col)
                else:
                    # Thick blunt padded front faces (y=11..13) facing straight forward
                    if y == 11:
                        if arm_idx == 0:
                            col = yellow[3] if x <= 7 else (yellow[2] if x <= 9 else yellow[1])
                        else:
                            col = yellow[3] if x <= 24 else (yellow[2] if x <= 27 else yellow[1])
                    elif y == 12:
                        # Stuffed horizontal bolster seam across blunt padded ends
                        if x in (3, 21):
                            col = yellow[3] if arm_idx == 0 else yellow[2]
                        elif x in (10, 28):
                            col = yellow[1]
                        else:
                            col = yellow[1] if (x % 2 == 0) else yellow[2]
                    else:  # y == 13
                        if arm_idx == 0:
                            col = yellow[2] if x <= 7 else yellow[1]
                        else:
                            col = yellow[2] if x <= 24 else yellow[1]
                    put(img, x, y, col)

    # Smooth inner neck corner transitions at (11,6), (20,6)
    put(img, 11, 6, yellow[1])
    put(img, 20, 6, yellow[2])
    put(img, 11, 7, yellow[0])
    put(img, 20, 7, yellow[0])

    # 3. Tarred leather across the top (arch y=1..4, extending onto upper shoulders y=2..6)
    leather_rows = {
        1: [(8, 23)],
        2: [(6, 25)],
        3: [(5, 26)],
        4: [(4, 27)],
        5: [(4, 11), (20, 27)],
        6: [(4, 10), (21, 27)],
    }
    for y, spans in leather_rows.items():
        for xl, xr in spans:
            for x in range(xl, xr + 1):
                # Outline of tarred leather reinforcement
                if (
                    y == 1
                    or x == xl
                    or x == xr
                    or (y == 4 and 12 <= x <= 19)
                    or (y == 5 and x in (11, 20))
                    or y == 6
                ):
                    put(img, x, y, kuro[0])
                else:
                    # Oily top-left sheen on pitch-black tarred leather
                    if y == 2 and 8 <= x <= 14:
                        col = kuro[5] if x in (10, 11) else kuro[4]
                    elif (y == 3 and 6 <= x <= 13) or (y == 4 and 5 <= x <= 9):
                        col = kuro[4] if x <= 8 else kuro[3]
                    elif x < 18:
                        col = kuro[3] if y <= 3 else kuro[2]
                    elif x < 23:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                    put(img, x, y, col)

    # Heavy saddle-stitching accents where tarred leather binds to ochre canvas
    for sx in (6, 8, 23, 25):
        put(img, sx, 5, yellow[3] if sx < 15 else yellow[2])
    for sx in (13, 16, 18):
        put(img, sx, 3, kuro[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-signal-paddle-rack", (32, 32), build_signal_paddle_rack()),
        ("fa-harbor-rolled-boat-cover", (48, 32), build_rolled_boat_cover()),
        ("fa-harbor-porters-shoulder-pad", (32, 16), build_porters_shoulder_pad()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()