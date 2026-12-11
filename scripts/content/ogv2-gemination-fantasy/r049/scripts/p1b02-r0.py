import sys
import os
import math
from PIL import Image

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)


def validate_sprite(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_scoop_wheel_toy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tl = PAL["teal"]
    rd = PAL["red"]
    br = PAL["brick"]
    gl = PAL["glass"]
    yw = PAL["yellow"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Soft opaque contact shadow under the clay basin
    for y in range(25, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 27.5) / 2.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                px(img, x, y, ink[0] if d < 0.65 else pv[0])

    # 2. Oval clay play basin (3/4 top-down: visible top rim + water + rounded clay belly)
    # Front/outer clay bowl body
    for y in range(18, 30):
        for x in range(2, 30):
            top_d = ((x - 15.5) / 13.0) ** 2 + ((y - 21.0) / 4.2) ** 2
            bot_d = ((x - 15.5) / 12.2) ** 2 + ((y - 24.3) / 4.9) ** 2
            in_body = (y <= 21 and top_d <= 1.0) or (21 < y <= 24 and abs(x - 15.5) <= 12.8 - (y - 21) * 0.2) or (y > 24 and bot_d <= 1.0)
            if in_body:
                px(img, x, y, br[0])

    # Shade clay exterior wall (below top rim)
    for y in range(21, 29):
        for x in range(3, 29):
            if img.getpixel((x, y))[3] == 0:
                continue
            # Check neighbors for outline preservation
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32) or img.getpixel((nx, ny))[3] == 0 or img.getpixel((nx, ny)) in (ink[0], pv[0]):
                    is_edge = True
                    break
            if is_edge:
                continue
            norm_x = (x - 15.5) / 12.5
            if y >= 27:
                col = br[1] if norm_x > 0 else br[2]
            elif norm_x < -0.45:
                col = br[5] if y <= 24 else br[4]
            elif norm_x < 0.15:
                col = br[4] if y <= 25 else br[3]
            elif norm_x < 0.6:
                col = br[3] if y <= 24 else br[2]
            else:
                col = br[2] if y <= 23 else br[1]
            px(img, x, y, col)

    # Top elliptical clay rim (3/4 top plane of basin)
    for y in range(16, 26):
        for x in range(2, 30):
            d_out = ((x - 15.5) / 13.0) ** 2 + ((y - 20.8) / 4.2) ** 2
            d_in = ((x - 15.5) / 10.6) ** 2 + ((y - 21.0) / 2.9) ** 2
            if d_out <= 1.0:
                if d_out > 0.84:
                    px(img, x, y, br[0])
                elif d_in > 1.0:
                    if y < 20 and x < 18:
                        px(img, x, y, br[6])
                    elif x < 14:
                        px(img, x, y, br[5])
                    elif y > 22 and x < 20:
                        px(img, x, y, br[5])
                    else:
                        px(img, x, y, br[4])
                else:
                    # Inner basin wall & water pool
                    water_d = ((x - 15.5) / 10.2) ** 2 + ((y - 21.4) / 2.5) ** 2
                    if y <= 19:
                        px(img, x, y, br[1] if x > 14 else br[2])
                    elif water_d <= 1.0:
                        if y == 20 and x < 16:
                            px(img, x, y, gl[4])
                        elif x > 20 or y >= 23:
                            px(img, x, y, gl[2])
                        else:
                            px(img, x, y, gl[3])
                    else:
                        px(img, x, y, br[0])

    # Decorative carved clay groove & highlights on front wall
    for x in range(7, 25):
        gy = 25 if 10 <= x <= 21 else 24
        px(img, x, gy, br[2] if x < 16 else br[1])
    px(img, 7, 23, br[6])
    px(img, 8, 23, br[6])
    px(img, 9, 24, br[6])

    # 3. Back arm of low red fork (behind wheel)
    # Anchored onto back-right clay rim / inner support
    for x, y, c in [
        (19, 13, rd[0]), (20, 13, rd[0]), (21, 14, rd[0]),
        (19, 14, rd[2]), (20, 14, rd[3]), (21, 15, rd[2]), (22, 15, rd[0]),
        (20, 15, rd[1]), (21, 16, rd[2]), (22, 16, rd[1]), (23, 16, rd[0]),
        (21, 17, rd[0]), (22, 17, rd[2]), (23, 17, rd[1]), (24, 17, rd[0]),
        (22, 18, rd[0]), (23, 18, rd[1]), (24, 18, rd[0]),
    ]:
        px(img, x, y, c)

    # Helper to draw a broad turquoise scoop cup with 3/4 top plane + front depth
    def draw_cup(x0, y0, w, h, mouth_dir):
        # Outer dark teal outline
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                # Slight rounded corners
                if (xx in (x0, x0 + w - 1)) and (yy in (y0, y0 + h - 1)):
                    continue
                px(img, xx, yy, tl[0])

        # Fill interior volume with 3/4 top plane & shaded front/side
        top_h = max(2, h // 3 + 1)
        for yy in range(y0 + 1, y0 + h - 1):
            for xx in range(x0 + 1, x0 + w - 1):
                is_corner = (xx in (x0 + 1, x0 + w - 2)) and (yy in (y0 + 1, y0 + h - 2))
                if is_corner and img.getpixel((xx, yy)) == (0, 0, 0, 0):
                    continue
                rel_y = yy - (y0 + 1)
                rel_x = xx - (x0 + 1)
                if rel_y < top_h:
                    # Top plane of cup
                    col = tl[5] if (rel_y == 0 and rel_x < w - 4) else tl[4]
                else:
                    # Front/bottom curved shell
                    if rel_x <= 1:
                        col = tl[4]
                    elif rel_x >= w - 4 or rel_y >= h - 3:
                        col = tl[2] if rel_x < w - 3 else tl[1]
                    else:
                        col = tl[3]
                px(img, xx, yy, col)

        # Carve hollow scoop opening depending on rotation around paddle wheel
        if mouth_dir == "right":  # Top cup scooping clockwise (opening on right/top-right)
            for yy in range(y0 + 1, y0 + h - 2):
                for xx in range(x0 + w - 4, x0 + w - 1):
                    px(img, xx, yy, tl[1] if yy > y0 + 2 else tl[0])
            vline(img, x0 + w - 5, y0 + 1, y0 + h - 3, tl[5])
        elif mouth_dir == "down":  # Right cup tipping downward
            for yy in range(y0 + 3, y0 + h - 1):
                for xx in range(x0 + 2, x0 + w - 2):
                    px(img, xx, yy, tl[1] if xx > x0 + 3 else tl[2])
            hline(img, x0 + 2, x0 + w - 3, y0 + 2, tl[5])
        elif mouth_dir == "up_water":  # Bottom cup dipping into water, filled with water!
            for yy in range(y0 + 1, y0 + 4):
                for xx in range(x0 + 2, x0 + w - 2):
                    if yy == y0 + 1:
                        px(img, xx, yy, tl[5] if xx < x0 + w - 3 else tl[4])
                    else:
                        px(img, xx, yy, gl[5] if xx < x0 + 5 else gl[4])
        elif mouth_dir == "up":  # Left cup lifting water upward (open top hollow)
            for yy in range(y0 + 1, y0 + 4):
                for xx in range(x0 + 2, x0 + w - 2):
                    if yy == y0 + 1:
                        px(img, xx, yy, tl[1])
                    else:
                        px(img, xx, yy, gl[4] if xx < x0 + 5 else tl[2])
            hline(img, x0 + 2, x0 + w - 3, y0 + 4, tl[5])

    # 4. Paddle spokes / wheel hub core (wood/gold axle + red cross-arms)
    # Wooden/brass inner spokes connecting 4 cups around center (15, 12)
    hline(img, 10, 20, 12, yw[1])
    hline(img, 10, 20, 13, yw[0])
    vline(img, 15, 7, 18, yw[2])
    vline(img, 16, 7, 18, yw[0])

    # 5. Four broad turquoise cups forming the paddle wheel:
    # Cup 1: Top cup (x=11..19, y=1..7)
    draw_cup(11, 1, 9, 7, "right")

    # Cup 2: Right cup (x=19..27, y=8..15)
    draw_cup(19, 8, 9, 7, "down")
    # Small water droplets spilling from right cup into basin
    px(img, 24, 16, gl[5])
    px(img, 24, 17, gl[4])
    px(img, 23, 19, gl[5])

    # Cup 3: Left cup (x=4..12, y=8..15)
    draw_cup(4, 8, 9, 7, "up")

    # Cup 4: Lowest cup dipping into the oval clay play basin (x=11..19, y=16..23)
    draw_cup(11, 16, 9, 7, "up_water")
    # Water ripples & bright splash ring around lowest cup in the basin
    for wx, wy, wc in [
        (9, 21, gl[5]), (10, 22, gl[6]), (11, 22, gl[5]), (12, 23, gl[6]),
        (13, 23, gl[5]), (18, 23, gl[5]), (19, 22, gl[6]), (20, 22, gl[5]),
        (21, 21, gl[4]), (10, 21, gl[4])
    ]:
        px(img, wx, wy, wc)

    # Central wheel hub & axle cap
    for yy in range(10, 16):
        for xx in range(13, 19):
            if (xx in (13, 18)) and (yy in (10, 15)):
                continue
            if xx == 13 or yy == 10 or xx == 18 or yy == 15:
                px(img, xx, yy, yw[0])
            elif yy == 11 and xx in (14, 15):
                px(img, xx, yy, yw[5])
            elif xx <= 15 and yy <= 13:
                px(img, xx, yy, yw[4])
            else:
                px(img, xx, yy, yw[2])

    # 6. Low red fork frame (sturdy Y-fork / U-cradle straddling the basin & supporting axle)
    # Front-left red fork stanchion rising from front-left rim/base up to hub axle, plus low red crossbar base
    fork_pixels = [
        # Left base foot gripping clay rim / side
        (5, 19, rd[0]), (6, 19, rd[0]), (7, 19, rd[0]), (8, 19, rd[0]),
        (5, 20, rd[0]), (6, 20, rd[4]), (7, 20, rd[3]), (8, 20, rd[0]),
        (5, 21, rd[0]), (6, 21, rd[3]), (7, 21, rd[2]), (8, 21, rd[0]),
        (6, 22, rd[0]), (7, 22, rd[0]),
        # Slanted front-left fork arm going up-right to axle (14, 13)
        (6, 18, rd[0]), (7, 18, rd[4]), (8, 18, rd[3]), (9, 18, rd[0]),
        (7, 17, rd[0]), (8, 17, rd[5]), (9, 17, rd[3]), (10, 17, rd[0]),
        (8, 16, rd[0]), (9, 16, rd[5]), (10, 16, rd[4]), (11, 16, rd[0]),
        (9, 15, rd[0]), (10, 15, rd[4]), (11, 15, rd[3]), (12, 15, rd[0]),
        (10, 14, rd[0]), (11, 14, rd[4]), (12, 14, rd[3]), (13, 14, rd[0]),
        # Bearing collar around front axle
        (12, 12, rd[0]), (13, 12, rd[0]), (14, 12, rd[0]),
        (11, 13, rd[0]), (12, 13, rd[5]), (13, 13, rd[4]), (14, 13, rd[3]), (15, 13, rd[0]),
        (12, 14, rd[3]), (13, 14, rd[2]), (14, 14, rd[0]),
        # Right fork arm mirror-anchored onto right basin rim (low red fork!)
        (24, 19, rd[0]), (25, 19, rd[0]), (26, 19, rd[0]),
        (23, 20, rd[0]), (24, 20, rd[4]), (25, 20, rd[2]), (26, 20, rd[0]),
        (23, 21, rd[0]), (24, 21, rd[3]), (25, 21, rd[1]), (26, 21, rd[0]),
        (24, 22, rd[0]), (25, 22, rd[0]),
        # Low curved red fork yoke dipping under wheel along outer edge to unite the two arms!
        (8, 20, rd[3]), (9, 20, rd[0]),
        (8, 21, rd[2]), (9, 21, rd[4]), (10, 21, rd[0]),
        (9, 22, rd[0]), (10, 22, rd[3]), (11, 22, rd[0]),
        (20, 22, rd[0]), (21, 22, rd[2]), (22, 22, rd[0]),
        (21, 21, rd[0]), (22, 21, rd[3]), (23, 21, rd[2]),
        (22, 20, rd[0]), (23, 20, rd[3]),
    ]
    for fx, fy, fc in fork_pixels:
        px(img, fx, fy, fc)

    # Gold axle pin tip in front of fork bearing
    px(img, 13, 13, yw[5])
    px(img, 14, 13, yw[3])

    return img


def draw_caravan_fig_roll():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fl = PAL["foliage"]
    gn = PAL["green"]
    ch = PAL["cha"]
    yw = PAL["yellow"]
    ak = PAL["aka"]
    mp = PAL["maple"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Contact shadow beneath oval palm-leaf board
    for y in range(11, 16):
        for x in range(1, 31):
            d = ((x - 15.5) / 14.8) ** 2 + ((y - 12.6) / 2.7) ** 2
            if d <= 1.0:
                px(img, x, y, ink[0] if d < 0.72 else pv[0])

    # 2. Oval palm-leaf board (3/4 top-down woven/ribbed palm frond platter)
    # Board front thickness (1-2px rim edge at y=9..14)
    for y in range(6, 15):
        for x in range(1, 31):
            d_top = ((x - 15.5) / 14.5) ** 2 + ((y - 10.2) / 4.2) ** 2
            d_bot = ((x - 15.5) / 14.5) ** 2 + ((y - 11.2) / 4.2) ** 2
            if d_top <= 1.0 or (y >= 10 and d_bot <= 1.0):
                px(img, x, y, fl[0])

    # Palm-leaf top surface with diagonal leaflet ribs
    for y in range(6, 14):
        for x in range(2, 30):
            d_top = ((x - 15.5) / 13.7) ** 2 + ((y - 10.1) / 3.5) ** 2
            if d_top <= 1.0:
                # Woven / ribbed palm frond pattern
                rib = (x + y * 2) % 4
                if y >= 13:
                    col = fl[2] if x > 15 else fl[3]
                elif x < 10 and y <= 10:
                    col = fl[5] if rib != 0 else fl[4]
                elif x > 22 and y >= 11:
                    col = fl[2] if rib == 0 else fl[3]
                else:
                    col = fl[4] if rib in (1, 2) else fl[3]
                px(img, x, y, col)

    # Central palm midrib spine & notched frond serrations along left/right tips
    hline(img, 3, 28, 10, fl[5])
    hline(img, 16, 28, 10, fl[4])
    px(img, 2, 10, gn[4])
    px(img, 3, 9, fl[5])
    px(img, 29, 10, fl[2])
    # Front thickness shading of board
    for x in range(4, 28):
        for y in range(12, 15):
            d_top = ((x - 15.5) / 13.8) ** 2 + ((y - 10.1) / 3.5) ** 2
            d_bot = ((x - 15.5) / 14.4) ** 2 + ((y - 11.1) / 4.1) ** 2
            if d_top > 1.0 and d_bot <= 0.88:
                px(img, x, y, fl[1] if x > 15 else fl[2])

    # 3. Thick fig-filled pastry log resting on left/center of board (x=4..18, y=2..11)
    # 3/4 view cylinder: golden-baked rounded top crust, warm brown front belly, flat cut right face showing spiral
    for y in range(2, 12):
        for x in range(4, 18):
            # Left rounded end of pastry log
            if x == 4 and (y < 4 or y > 9):
                continue
            if x == 5 and (y < 3 or y > 10):
                continue
            # Slight perspective slope
            y_shift = 0 if x < 11 else 1
            yy = y - y_shift
            if 2 <= yy <= 10:
                px(img, x, y, ch[0])

    # Pastry log crust shading (top plane + front face + baked score marks)
    for x in range(5, 17):
        y_shift = 0 if x < 11 else 1
        top_y = 3 + y_shift
        bot_y = 9 + y_shift
        for y in range(top_y, bot_y + 1):
            ry = y - top_y  # 0..6
            if x == 5 and (ry == 0 or ry == 6):
                continue
            if ry == 0:
                col = ch[7] if x < 13 else ch[6]
            elif ry == 1:
                col = ch[7] if (x % 3 != 0) else ch[6]
            elif ry == 2:
                col = ch[6]
            elif ry == 3:
                col = ch[5]
            elif ry == 4:
                col = ch[4]
            elif ry == 5:
                col = ch[3]
            else:
                col = ch[2]
            # Diagonal golden score slashes across top plane of pastry log
            if ry in (1, 2) and (x + ry) % 4 == 0:
                col = ch[4] if ry == 2 else ch[5]
            px(img, x, y, col)

    # Sesame / sugar specs on top plane of pastry log
    px(img, 7, 4, cr[6])
    px(img, 10, 4, cr[6])
    px(img, 13, 5, cr[5])

    # Cut cross-section face on right end of main log (x=15..19, y=3..11)
    def draw_spiral_face(cx, cy, rx, ry, crust_back_x=0):
        # Optional crust rim thickness on upper-left behind slice
        if crust_back_x > 0:
            for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
                for xx in range(int(cx - rx - crust_back_x - 1), int(cx + rx + 1)):
                    dx = (xx - (cx - crust_back_x * 0.6)) / (rx + 0.5)
                    dy = (yy - (cy - 0.5)) / (ry + 0.5)
                    if dx * dx + dy * dy <= 1.0:
                        if dx * dx + dy * dy > 0.72:
                            px(img, xx, yy, ch[0])
                        elif yy < cy:
                            px(img, xx, yy, ch[6] if yy < cy - 1 else ch[5])
                        else:
                            px(img, xx, yy, ch[3])

        # Slice face outline & golden dough interior
        for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
            for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (xx - cx) / rx
                dy = (yy - cy) / ry
                d = dx * dx + dy * dy
                if d <= 1.0:
                    if d > 0.76:
                        px(img, xx, yy, ch[1] if yy < cy else ch[0])
                    else:
                        px(img, xx, yy, cr[5] if (yy <= cy and xx <= cx) else cr[4])

    # Log cut face at right end of log (partially behind first slice)
    draw_spiral_face(16.5, 7.2, 2.8, 3.8, crust_back_x=0)
    # Dark fig spiral on log cut face
    for sx, sy, sc in [
        (16, 5, mp[1]), (17, 5, mp[1]), (18, 6, mp[0]),
        (18, 7, dw[1]), (17, 8, dw[0]), (16, 8, mp[0]),
        (15, 7, mp[1]), (16, 7, dw[0]), (17, 7, ak[4])
    ]:
        px(img, sx, sy, sc)

    # 4. Slice 1: Chunky slice tipped toward the viewer (x=17..24, y=4..12)
    # Tilted slightly right/down on the board so both golden crust rim & broad spiral center read clearly
    draw_spiral_face(21.0, 8.0, 3.3, 3.9, crust_back_x=2)
    # Explicit dark fig jam spiral coil inside Slice 1 (unmistakable swirl at 1x!)
    slice1_dough_And_fig = [
        # Outer crust highlight top-left
        (18, 5, ch[7]), (19, 4, ch[7]), (20, 4, ch[6]),
        # Pale pastry dough ring
        (20, 5, cr[5]), (21, 5, cr[5]), (22, 5, cr[4]),
        (19, 6, cr[5]), (23, 6, cr[4]),
        (19, 7, cr[5]), (23, 8, cr[3]),
        (19, 9, cr[4]), (20, 10, cr[3]), (21, 10, cr[3]), (22, 10, cr[3]),
        # Dark fig spiral swirl (starts outer top-right, curls clockwise into center!)
        (22, 6, mp[1]), (23, 7, mp[0]), (22, 9, mp[0]), (21, 9, dw[1]),
        (20, 9, mp[1]), (20, 8, dw[0]), (20, 7, mp[0]), (21, 6, mp[1]),
        # Inner dough gap separating spiral turns
        (21, 7, cr[5]), (22, 7, cr[4]), (22, 8, cr[4]),
        # Deep dark spiral core + tiny golden fig seed highlight
        (21, 8, dw[0]), (20, 6, cr[5]),
    ]
    for sx, sy, sc in slice1_dough_And_fig:
        px(img, sx, sy, sc)
    px(img, 20, 8, yw[4])  # tiny fig seed glint in jam!

    # 5. Slice 2: Second chunky slice tipped further forward/right toward viewer (x=22..29, y=5..13)
    draw_spiral_face(26.2, 8.6, 3.3, 3.8, crust_back_x=2)
    slice2_pixels = [
        # Baked top-left crust rim of tipped slice
        (23, 6, ch[6]), (24, 5, ch[7]), (25, 5, ch[6]), (23, 7, ch[5]), (23, 8, ch[4]),
        # Dough face
        (25, 6, cr[5]), (26, 6, cr[5]), (27, 6, cr[4]),
        (24, 7, cr[5]), (28, 7, cr[4]),
        (24, 8, cr[5]), (28, 9, cr[3]),
        (24, 9, cr[4]), (25, 11, cr[3]), (26, 11, cr[3]), (27, 11, cr[3]),
        # Clear dark fig spiral center
        (27, 7, mp[1]), (28, 8, mp[0]), (27, 10, mp[0]), (26, 10, dw[1]),
        (25, 10, mp[1]), (25, 9, dw[0]), (25, 8, mp[0]), (26, 7, mp[1]),
        # Inner dough coil between fig rings
        (26, 8, cr[5]), (27, 8, cr[4]), (27, 9, cr[4]),
        # Center dark fig core + seed
        (26, 9, dw[0]), (25, 7, cr[5]), (25, 9, yw[4]),
    ]
    for sx, sy, sc in slice2_pixels:
        px(img, sx, sy, sc)

    return img


def draw_desert_teardrop_mirror():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    og = PAL["orange"]
    cd = PAL["cedar"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Ground contact shadow under squat copper cradle (y=39..46)
    for y in range(39, 47):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.5) ** 2 + ((y - 42.5) / 3.5) ** 2
            if d <= 1.0:
                px(img, x, y, ink[0] if d < 0.72 else pv[0])

    # 2. Squat copper cradle base (3/4 top-down oval/stepped copper plinth + curved cradle arms)
    # Bottom heavy oval copper foot (y=35..45)
    for y in range(34, 46):
        for x in range(4, 28):
            d_top = ((x - 15.5) / 11.2) ** 2 + ((y - 38.2) / 3.4) ** 2
            d_bot = ((x - 15.5) / 11.6) ** 2 + ((y - 41.2) / 3.7) ** 2
            if d_top <= 1.0 or (38 <= y <= 41 and abs(x - 15.5) <= 11.4) or d_bot <= 1.0:
                px(img, x, y, fw[0])

    # Shade squat copper plinth (distinct 3/4 top elliptical plane + hammered front band)
    for y in range(35, 45):
        for x in range(5, 27):
            if img.getpixel((x, y))[3] == 0 or img.getpixel((x, y)) in (ink[0], pv[0]):
                continue
            d_top = ((x - 15.5) / 10.3) ** 2 + ((y - 38.2) / 2.6) ** 2
            d_bot = ((x - 15.5) / 10.7) ** 2 + ((y - 41.2) / 2.9) ** 2
            if d_top <= 1.0:
                # Top plane of copper cradle base (visible 3/4 ellipse with recessed dish)
                d_dish = ((x - 15.5) / 7.5) ** 2 + ((y - 38.4) / 1.7) ** 2
                if d_dish <= 1.0:
                    col = fw[1] if y < 39 else fw[2]
                else:
                    if x < 13 and y <= 38:
                        col = og[5]
                    elif x < 18:
                        col = fw[4]
                    else:
                        col = fw[3]
                px(img, x, y, col)
            elif (38 < y <= 41 and abs(x - 15.5) <= 10.6) or d_bot <= 1.0:
                # Front vertical face of squat copper pedestal
                nx = (x - 15.5) / 10.6
                hammer = ((x // 2 + y) % 3 == 0)
                if nx < -0.45:
                    col = og[4] if not hammer else fw[4]
                elif nx < 0.1:
                    col = fw[4] if not hammer else og[4]
                elif nx < 0.55:
                    col = fw[3] if not hammer else fw[2]
                else:
                    col = fw[2] if y < 42 else fw[1]
                px(img, x, y, col)

    # Squat copper cradle arms curving up from left & right of plinth to side pivots at y=25
    # Left cradle post (x=2..7, y=24..39) & Right cradle post (x=24..29, y=24..39)
    # Plus low front cradle cross-arch dipping under the teardrop mirror belly at y=36..39
    for y in range(25, 40):
        # Slight outward bow like a squat U-cradle
        bow = int(1.5 * math.sin((y - 25) / 14.0 * math.pi))
        lx0 = 4 - bow
        lx1 = 7 - (1 if y < 30 else 0)
        for x in range(lx0, lx1 + 1):
            if x == lx0 or x == lx1 or y == 39:
                px(img, x, y, fw[0])
            elif x == lx0 + 1:
                px(img, x, y, og[5] if y < 33 else fw[4])
            else:
                px(img, x, y, fw[3] if (y % 3 != 0) else fw[2])

        rx0 = 24 + (1 if y < 30 else 0)
        rx1 = 27 + bow
        for x in range(rx0, rx1 + 1):
            if x == rx0 or x == rx1 or y == 39:
                px(img, x, y, fw[0])
            elif x == rx0 + 1:
                px(img, x, y, fw[4] if y < 32 else fw[3])
            else:
                px(img, x, y, fw[2] if (y % 3 != 0) else fw[1])

    # Squat front cradle yoke arch connecting left and right uprights across y=35..39
    for x in range(6, 26):
        arch_y = 36 + int(1.8 * (1.0 - ((x - 15.5) / 10.0) ** 2))
        px(img, x, arch_y - 1, fw[0])
        px(img, x, arch_y, og[4] if x < 14 else (fw[3] if x < 20 else fw[2]))
        px(img, x, arch_y + 1, fw[2] if x < 16 else fw[1])
        px(img, x, arch_y + 2, fw[0])

    # 3. Tilted Pointed Teardrop Mirror (3/4 top-down tilted backward: thick hammered top/back copper depth + front rim + blue glass)
    # Helper function defining teardrop signed-like membership:
    # Pointed apex at (cx, top_y), bulbous bottom centered around y_bulb with radius rx, ry
    def in_teardrop(x, y, cx, top_y, bot_y, max_rx):
        if y < top_y or y > bot_y:
            return False, 0.0
        t = (y - top_y) / float(bot_y - top_y)  # 0 at pointed tip, 1 at bottom
        # Teardrop width profile: sharp point at t=0, widest at t ~ 0.68, rounded semicircle bottom at t=1
        if t < 0.68:
            u = t / 0.68
            half_w = max_rx * (0.12 * u + 0.88 * (u ** 1.35))
        else:
            u = (t - 0.68) / 0.32
            half_w = max_rx * math.sqrt(max(0.0, 1.0 - u * u))
        if half_w <= 0.1:
            return abs(x - cx) <= 0.6, 0.0
        dx = abs(x - cx) / half_w
        return dx <= 1.0, dx

    # Back/top plane thickness of tilted teardrop frame (shifted up-left/up by 3-4px to show 3/4 backward tilt!)
    for y in range(2, 35):
        for x in range(5, 27):
            inside_back, dx_b = in_teardrop(x, y, 15.5, 2, 33, 9.6)
            if inside_back:
                px(img, x, y, fw[0])

    # Shade visible 3/4 top/side copper thickness band of the tilted teardrop frame
    for y in range(3, 34):
        for x in range(5, 27):
            if img.getpixel((x, y)) != fw[0]:
                continue
            # Keep 1px outer dark copper outline
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                in_b, _ = in_teardrop(nx, ny, 15.5, 2, 33, 9.6)
                if not in_b:
                    edge = True
                    break
            if edge:
                continue
            # Hammered dimple texture on top bevel plane
            dimple = ((x + y) % 3 == 0)
            if x <= 15:
                col = og[5] if not dimple else og[4]
            elif x <= 19:
                col = fw[4] if not dimple else og[4]
            else:
                col = fw[3] if not dimple else fw[2]
            px(img, x, y, col)

    # Front face of thick hammered copper teardrop rim (y=5..36)
    for y in range(5, 37):
        for x in range(5, 27):
            in_front, _ = in_teardrop(x, y, 15.5, 5, 36, 9.5)
            if not in_front:
                continue
            # Check if on outer boundary of front face
            front_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                inf_n, _ = in_teardrop(nx, ny, 15.5, 5, 36, 9.5)
                if not inf_n:
                    front_edge = True
                    break

            if front_edge:
                # Top-left ridge between 3/4 top bevel and front rim gets bright specular highlight!
                in_back_here, _ = in_teardrop(x, y, 15.5, 2, 33, 9.6)
                if in_back_here and y < 27 and x <= 19:
                    px(img, x, y, og[5] if x < 16 else fw[4])
                elif in_back_here and y < 27 and x > 19:
                    px(img, x, y, fw[2])
                else:
                    px(img, x, y, fw[0])
            else:
                # Thick hammered copper front rim (3px wide!)
                in_glass, _ = in_teardrop(x, y, 15.5, 10, 33, 6.6)
                if not in_glass:
                    # Hammered facet pattern (alternating warm orange/copper cells)
                    cell = ((x // 2) + (y // 2)) % 3
                    if x < 13 and y < 26:
                        col = og[5] if cell == 0 else (og[4] if cell == 1 else fw[4])
                    elif x < 18 and y < 31:
                        col = og[4] if cell == 0 else (fw[4] if cell == 1 else fw[3])
                    else:
                        col = fw[3] if cell == 0 else (fw[2] if cell == 1 else fw[1])
                    px(img, x, y, col)

    # Pointed finial tip accent at apex of teardrop
    px(img, 15, 2, fw[0])
    px(img, 16, 2, fw[0])
    px(img, 15, 3, og[5])
    px(img, 16, 3, fw[4])
    px(img, 15, 4, og[5])
    px(img, 16, 4, og[4])

    # 4. Recessed inner bezel & Blue Reflective Mirror Face (y=10..33)
    for y in range(10, 34):
        for x in range(8, 24):
            in_glass, _ = in_teardrop(x, y, 15.5, 10, 33, 6.6)
            if not in_glass:
                continue
            # 1px inner bezel shadow at top-left, bright bottom-right copper catchlight
            glass_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                ing_n, _ = in_teardrop(nx, ny, 15.5, 10, 33, 6.6)
                if not ing_n:
                    glass_edge = True
                    break
            if glass_edge:
                if y < 22 and x <= 17:
                    px(img, x, y, fw[0])
                elif y >= 31 and x >= 14:
                    px(img, x, y, og[4])
                else:
                    px(img, x, y, gl[0])
                continue

            # Rich blue reflective glass gradient + crisp diagonal mirror sheen
            diag = (x - 10) + (y - 13)
            diag2 = (x - 10) * 2 + (y - 14)
            if diag in (5, 6, 7):
                col = wh[6] if diag == 6 else gl[6]
            elif diag in (10, 11):
                col = gl[6] if diag == 10 else gl[5]
            elif y < 18:
                col = bl[4] if x < 16 else bl[3]
            elif y < 26:
                col = gl[4] if x < 15 else bl[3]
            else:
                col = bl[2] if x > 16 else gl[3]
            px(img, x, y, col)

    # Extra crisp sparkle star on upper-left blue mirror face
    px(img, 13, 17, wh[6])
    px(img, 13, 16, gl[6])
    px(img, 12, 17, gl[6])
    px(img, 14, 17, gl[6])
    px(img, 13, 18, gl[6])

    # 5. Two round side pivots (prominent round copper/brass trunnion knobs clamping the frame to cradle arms)
    def draw_round_pivot(cx, cy, is_left):
        # 6x6 round boss with 3/4 cylindrical volume
        for yy in range(cy - 3, cy + 3):
            for xx in range(cx - 3, cx + 3):
                dx = xx - (cx - 0.5)
                dy = yy - (cy - 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 8.5:
                    if d2 >= 5.2:
                        px(img, xx, yy, fw[0])
                    elif dx < 0 and dy < 0:
                        px(img, xx, yy, og[5])
                    elif dx < 0.8 and dy < 0.8:
                        px(img, xx, yy, og[4])
                    elif is_left:
                        px(img, xx, yy, fw[4] if dy < 1 else fw[2])
                    else:
                        px(img, xx, yy, fw[3] if dy < 1 else fw[1])
        # Center screw slot / bright cap dot
        px(img, cx - 1, cy - 1, PAL["yellow"][5])
        px(img, cx, cy, fw[1])

    draw_round_pivot(5, 25, True)
    draw_round_pivot(27, 25, False)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-oasis-scoop-wheel-toy": (draw_scoop_wheel_toy(), (32, 32)),
        "fa-caravan-fig-roll": (draw_caravan_fig_roll(), (32, 16)),
        "fa-desert-teardrop-mirror": (draw_desert_teardrop_mirror(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size {img.size} != {expected_size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()