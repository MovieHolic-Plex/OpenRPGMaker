import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = set()
RAMP = {}
for _name, _shades in PALETTE.items():
    _rgba_list = []
    for _h in _shades:
        _rgb = hex_to_rgb(_h)
        ALLOWED_RGB.add(_rgb)
        _rgba_list.append((_rgb[0], _rgb[1], _rgb[2], 255))
    RAMP[_name] = _rgba_list


class SpriteCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.img.putpixel((ix, iy), color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([int(x0), int(y0), int(x1), int(y1)], fill=color)

    def poly(self, pts, color):
        self.draw.polygon([(int(x), int(y)) for (x, y) in pts], fill=color)

    def line(self, x0, y0, x1, y1, color):
        self.draw.line([(int(x0), int(y0)), (int(x1), int(y1))], fill=color, width=1)

    def is_border(self, mask, x, y):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in mask:
                return True
        return False


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_frozen_shirt():
    """id: fa-frozen-trousers-washtub (32x32)
    A blue striped shirt stands frozen on its hem in the snow,
    with stiff outstretched sleeves and white ice crusting the open collar.
    """
    cv = SpriteCanvas(32, 32)
    blue = RAMP["blue"]
    navy = RAMP["navy"]
    cw = RAMP["coolwhite"]
    wh = RAMP["white"]
    gl = RAMP["glass"]
    tl = RAMP["tile"]

    # 1. Soft opaque contact shadow under the snow mound
    for y in range(24, 31):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.5) ** 2 + ((y - 26.8) / 3.8) ** 2
            if d <= 1.0:
                cv.px(x, y, tl[0] if y >= 29 else tl[1])

    # 2. 3/4 Snowbank mound where the shirt stands frozen on its hem
    snow_mask = set()
    for y in range(20, 30):
        for x in range(2, 30):
            d_main = ((x - 15.5) / 13.2) ** 2 + ((y - 25.0) / 4.5) ** 2
            d_left = ((x - 7.8) / 5.8) ** 2 + ((y - 25.6) / 3.4) ** 2
            d_right = ((x - 23.2) / 5.8) ** 2 + ((y - 25.8) / 3.3) ** 2
            if min(d_main, d_left, d_right) <= 1.0:
                snow_mask.add((x, y))

    for (x, y) in snow_mask:
        if cv.is_border(snow_mask, x, y):
            cv.px(x, y, tl[1] if y >= 28 else cw[0])
        else:
            # Top-left lit snow plane vs shaded lower-right front
            lit = (15.5 - x) * 0.08 + (24.5 - y) * 0.35
            if lit > 0.85:
                col = wh[6]
            elif lit > 0.35:
                col = cw[5]
            elif lit > -0.15:
                col = cw[4]
            elif lit > -0.65:
                col = cw[3]
            else:
                col = cw[2]

            # Cast shadow from standing shirt & outstretched sleeves onto snow
            if 9 <= x <= 25 and 23 <= y <= 27:
                if x >= 14:
                    col = cw[1] if y <= 25 else cw[2]
                elif y >= 25:
                    col = cw[2]
            if (3 <= x <= 7 and y == 23) or (24 <= x <= 28 and 24 <= y <= 25):
                col = cw[2] if x < 15 else cw[1]
            cv.px(x, y, col)

    # 3. Shirt silhouette (torso standing stiffly on flared hem + stiff outstretched sleeves)
    shirt_mask = set()
    torso_bounds = {}

    for y in range(6, 27):
        if y <= 9:
            hw = 4.2 + (y - 6) * 0.65
        elif y <= 13:
            hw = 6.0 - (y - 9) * 0.12
        else:
            hw = 5.5 + (y - 13) * 0.22

        for x in range(7, 25):
            if abs(x - 15.5) <= hw:
                y_hem = 23.2 + 2.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.0) ** 2))
                if y <= round(y_hem):
                    shirt_mask.add((x, y))
                    torso_bounds[y] = hw

    # Stiff outstretched left sleeve (x=1..10) & right sleeve (x=21..30)
    sleeve_span = {}
    for x in range(1, 11):
        t = (10 - x) / 9.0
        yt = round(6.7 + 1.9 * t)
        yb = round(12.6 + 1.5 * t)
        sleeve_span[x] = (yt, yb)
        for y in range(yt, yb + 1):
            shirt_mask.add((x, y))

    for x in range(21, 31):
        t = (x - 21) / 9.0
        yt = round(6.7 + 1.9 * t)
        yb = round(12.6 + 1.5 * t)
        sleeve_span[x] = (yt, yb)
        for y in range(yt, yb + 1):
            shirt_mask.add((x, y))

    # Paint shirt body & vertical stripes with 3/4 cylindrical + top-plane lighting
    for (x, y) in shirt_mask:
        if cv.is_border(shirt_mask, x, y):
            cv.px(x, y, blue[0])
            continue

        in_left_sleeve = x <= 9 or (x == 10 and y <= 12)
        in_right_sleeve = x >= 22 or (x == 21 and y <= 12)

        if in_left_sleeve and x in sleeve_span:
            yt, yb = sleeve_span[x]
            ry = y - yt
            if ry <= 1:
                col = blue[4]
            elif ry == 2:
                col = cw[5] if x <= 7 else wh[6]
            elif ry == 3:
                col = blue[3]
            elif ry == 4:
                col = cw[3]
            else:
                col = blue[2]
            cv.px(x, y, col)
        elif in_right_sleeve and x in sleeve_span:
            yt, yb = sleeve_span[x]
            ry = y - yt
            if ry <= 1:
                col = blue[3]
            elif ry == 2:
                col = cw[3]
            elif ry == 3:
                col = blue[2]
            elif ry == 4:
                col = cw[1]
            else:
                col = blue[1]
            cv.px(x, y, col)
        else:
            hw = torso_bounds.get(y, 6.5)
            nx = (x - 15.5) / max(1.0, hw)
            # Determine lighting zone (0 darkest right -> 4 brightest top-left shoulder)
            score = -nx * 1.6 + (11.5 - y) * 0.14
            if y <= 10:
                score += 0.75
            if y == 16:
                score -= 0.45  # stiff frozen waist crease

            if score > 1.35:
                zone = 4
            elif score > 0.55:
                zone = 3
            elif score > -0.25:
                zone = 2
            elif score > -1.05:
                zone = 1
            else:
                zone = 0

            # Flared vertical stripe coordinate
            u = round((x - 15.5) * (6.2 / max(4.5, hw)))
            is_stripe = abs(u) >= 2 and (abs(u) % 3 == 2)

            blue_shades = [blue[1], blue[2], blue[3], blue[4], blue[5]]
            stripe_shades = [cw[1], cw[2], cw[4], cw[5], wh[6]]
            cv.px(x, y, stripe_shades[zone] if is_stripe else blue_shades[zone])

    # Shoulder seams & right open 3/4 sleeve cuff hollow
    for y in range(8, 13):
        cv.px(9, y, blue[2])
        cv.px(22, y, blue[1])
    for y in range(10, 14):
        cv.px(29, y, navy[0])
        cv.px(28, y, cw[3])
    for y in range(10, 14):
        cv.px(2, y, cw[5] if y <= 11 else cw[3])

    # Center front button placket & frozen buttons
    for y in range(10, 25):
        cv.px(15, y, blue[4] if y <= 13 else blue[3])
        cv.px(16, y, blue[2])
    for by in (12, 15, 18, 21):
        cv.px(15, by, navy[0])

    # 4. 3/4 Open collar interior + chunky white ice crusting the open collar
    collar_ice = [
        (12, 4), (13, 3), (14, 3), (15, 3), (16, 3), (17, 3), (18, 3), (19, 4),
        (10, 5), (11, 4), (11, 5), (20, 4), (20, 5), (21, 5),
        (10, 6), (11, 6), (12, 6), (19, 6), (20, 6), (21, 6),
        (10, 7), (11, 7), (12, 7), (19, 7), (20, 7), (21, 7),
        (11, 8), (12, 8), (13, 8), (14, 8), (17, 8), (18, 8), (19, 8), (20, 8),
        (12, 9), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (18, 9), (19, 9),
        (14, 10), (15, 10), (17, 10),
    ]
    ice_set = set(collar_ice)
    for (x, y) in collar_ice:
        if y == 3 or (x in (10, 21) and y == 5) or (y == 4 and x in (11, 20)):
            cv.px(x, y, cw[0])
        elif x <= 14 and y <= 7:
            cv.px(x, y, wh[6])
        elif x <= 16 and y <= 8:
            cv.px(x, y, cw[5])
        elif x >= 19 and y >= 7:
            cv.px(x, y, gl[4] if (x, y) not in ((21, 7), (20, 8)) else cw[0])
        else:
            cv.px(x, y, gl[6] if y <= 6 else cw[3])

    # Extra bright white ice crust knobs around the collar rim
    for (ix, iy, ic) in [
        (13, 4, wh[6]), (14, 4, wh[6]), (15, 4, cw[5]), (16, 4, cw[5]), (17, 4, gl[6]), (18, 4, cw[3]),
        (11, 6, wh[6]), (12, 7, wh[6]), (13, 8, wh[6]), (14, 9, cw[5]),
        (18, 8, gl[6]), (19, 7, cw[4]), (17, 9, gl[5]), (15, 10, gl[5]),
    ]:
        cv.px(ix, iy, ic)

    # Dark hollow open neck visible inside the ice-crusted collar
    for y in range(5, 8):
        for x in range(13, 19):
            if (y == 5 and 13 <= x <= 18) or (y == 6 and 12 < x < 19) or (y == 7 and 14 <= x <= 17):
                if (x, y) not in ((13, 8), (18, 8)):
                    cv.px(x, y, blue[1] if y == 5 else navy[0])

    # 5. Icicles under stiff sleeves & white frost crust gripping the bottom hem into the snow
    icicles = [
        # Left sleeve icicles
        (2, 15, gl[2]), (2, 16, gl[6]), (2, 17, gl[3]),
        (5, 14, gl[6]), (5, 15, gl[4]),
        (7, 13, gl[6]), (7, 14, gl[3]),
        # Right sleeve icicles
        (24, 13, gl[5]), (24, 14, gl[3]),
        (26, 14, gl[6]), (26, 15, gl[3]),
        (29, 15, gl[5]), (29, 16, gl[4]), (29, 17, gl[2]),
    ]
    for (ix, iy, ic) in icicles:
        cv.px(ix, iy, ic)

    # Frost & ice crust welding the flared bottom hem to the snowbank
    for x in range(8, 24):
        yh = round(23.2 + 2.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.0) ** 2)))
        cv.px(x, yh, cw[0] if x in (8, 23) else (cw[4] if x < 16 else gl[5]))
        cv.px(x, yh - 1, wh[6] if x < 14 else (cw[5] if x < 18 else gl[6]))
        if x % 3 == 0:
            cv.px(x, yh - 2, gl[6] if x < 16 else gl[4])

    return cv.img


def draw_snowbound_spinning_wheel():
    """id: fa-snowbound-spinning-wheel (32x32)
    A dark wooden spinning wheel rises halfway from a snowbank,
    with a white rim cap and a thick twist of red wool on the spindle.
    """
    cv = SpriteCanvas(32, 32)
    dw = RAMP["darkwood"]
    wd = RAMP["wood"]
    rd = RAMP["red"]
    cw = RAMP["coolwhite"]
    wh = RAMP["white"]
    tl = RAMP["tile"]
    st = RAMP["steel"]
    sw = RAMP["straw"]

    # 1. Soft opaque contact shadow under the snowbank
    for y in range(25, 31):
        for x in range(1, 31):
            d = ((x - 15.5) / 14.6) ** 2 + ((y - 27.2) / 3.5) ** 2
            if d <= 1.0:
                cv.px(x, y, tl[0] if y >= 29 else tl[1])

    # 2. 3/4 Snowbank across lower half of canvas (y=17..29)
    snow_mask = set()
    for y in range(17, 30):
        for x in range(1, 31):
            d1 = ((x - 15.5) / 14.5) ** 2 + ((y - 24.2) / 5.4) ** 2
            d2 = ((x - 22.0) / 8.2) ** 2 + ((y - 22.8) / 4.8) ** 2
            d3 = ((x - 8.5) / 7.5) ** 2 + ((y - 23.6) / 4.5) ** 2
            if min(d1, d2, d3) <= 1.0:
                snow_mask.add((x, y))

    for (x, y) in snow_mask:
        if cv.is_border(snow_mask, x, y):
            cv.px(x, y, tl[1] if y >= 28 else cw[0])
        else:
            lit = (14.5 - x) * 0.06 + (22.5 - y) * 0.34
            if lit > 0.85:
                col = wh[6]
            elif lit > 0.35:
                col = cw[5]
            elif lit > -0.15:
                col = cw[4]
            elif lit > -0.65:
                col = cw[3]
            else:
                col = cw[2]

            # Cast shadow on snowbank from spinning wheel & angled stock
            if 13 <= x <= 29 and 21 <= y <= 26:
                col = cw[1] if (y <= 24 and x >= 18) else cw[2]
            if 5 <= x <= 14 and 21 <= y <= 24:
                col = cw[2]
            cv.px(x, y, col)

    # 3. Large dark wooden wheel rising halfway from the snowbank (cx=21.5, cy=12.8)
    # 3a. Back/top 3/4 thickness plane of the wooden rim (shifted -1.5, -1.0)
    back_rim = set()
    for y in range(3, 21):
        for x in range(13, 30):
            do = ((x - 20.5) / 7.2) ** 2 + ((y - 12.0) / 8.2) ** 2
            di = ((x - 20.5) / 5.0) ** 2 + ((y - 12.0) / 6.0) ** 2
            if di >= 1.0 >= do:
                back_rim.add((x, y))

    for (x, y) in back_rim:
        if cv.is_border(back_rim, x, y):
            cv.px(x, y, dw[0])
        else:
            if x <= 21 and y <= 11:
                cv.px(x, y, wd[5] if y <= 8 else dw[5])
            else:
                cv.px(x, y, dw[3] if y <= 13 else dw[2])

    # 3b. Radiating spokes (clipped above snowline y <= 20)
    cx_w, cy_w = 22, 13
    spoke_targets = [
        (22, 6), (26, 8), (28, 13), (26, 18),
        (22, 19), (18, 18), (16, 13), (18, 8),
    ]
    for (tx, ty) in spoke_targets:
        cv.line(cx_w, cy_w, tx, ty, dw[3] if ty <= 13 else dw[1])
        if tx < cx_w and ty <= 13:
            cv.px((cx_w + tx) // 2, (cy_w + ty) // 2, dw[4])

    # 3c. Front wooden wheel rim face
    front_rim = set()
    for y in range(4, 21):
        for x in range(14, 30):
            do = ((x - 22.0) / 7.0) ** 2 + ((y - 13.0) / 8.0) ** 2
            di = ((x - 22.0) / 5.0) ** 2 + ((y - 13.0) / 6.0) ** 2
            if di >= 1.0 >= do:
                front_rim.add((x, y))

    for (x, y) in front_rim:
        if cv.is_border(front_rim, x, y):
            cv.px(x, y, dw[0])
        else:
            score = (21.5 - x) * 0.16 + (12.5 - y) * 0.18
            if score > 0.7:
                cv.px(x, y, dw[5])
            elif score > 0.0:
                cv.px(x, y, dw[4])
            elif score > -0.7:
                cv.px(x, y, dw[3])
            else:
                cv.px(x, y, dw[2])

    # Wheel axle supports rising from bench/snow & 3D turned wooden hub
    for y in range(14, 20):
        cv.px(18, y, dw[0])
        cv.px(19, y, dw[3])
        cv.px(23, y, dw[2])
        cv.px(24, y, dw[0])

    # Turned 3D central hub
    cv.rect(20, 11, 23, 14, dw[0])
    cv.px(20, 11, wd[5])
    cv.px(21, 11, dw[5])
    cv.px(20, 12, dw[5])
    cv.px(21, 12, dw[4])
    cv.px(22, 12, dw[3])
    cv.px(21, 13, dw[3])
    cv.px(22, 13, dw[2])

    # 4. Slanted 3/4 Darkwood Stock / Table Bench & submerged leg stub (x=3..19, y=14..22)
    # Submerged front-left leg stub entering snow
    for y in range(18, 22):
        cv.px(6, y, dw[0])
        cv.px(7, y, dw[3])
        cv.px(8, y, dw[1])
        cv.px(9, y, dw[0])

    # Top plane and front vertical face of angled bench plank
    for x in range(3, 19):
        y_base = 14 + (x - 3) // 5
        # Outline top & bottom
        cv.px(x, y_base, dw[0])
        cv.px(x, y_base + 1, wd[5] if x <= 9 else dw[5])
        cv.px(x, y_base + 2, dw[4] if x <= 13 else dw[3])
        cv.px(x, y_base + 3, dw[2])
        cv.px(x, y_base + 4, dw[1])
        cv.px(x, y_base + 5, dw[0])
    for dy in range(0, 6):
        cv.px(3, 14 + dy, dw[0])
        cv.px(18, 17 + dy, dw[0])

    # 5. Drive band cord connecting wheel to spindle pulley
    cv.line(13, 10, 16, 8, sw[4])
    cv.line(13, 12, 16, 14, sw[2])

    # Upright maiden posts & horizontal spindle shaft on left of bench
    for y in range(9, 15):
        cv.px(4, y, dw[4] if y <= 11 else dw[3])
        cv.px(3, y, dw[0])
    cv.px(4, 8, dw[0])
    for y in range(10, 16):
        cv.px(12, y, dw[3])
        cv.px(13, y, dw[0])
    cv.px(12, 9, dw[0])

    # Steel spindle point projecting left + pulley whorl on right
    cv.px(1, 11, st[0])
    cv.px(2, 11, st[5])
    cv.px(3, 11, st[3])
    cv.px(13, 10, dw[4])
    cv.px(13, 11, dw[5])
    cv.px(13, 12, dw[2])

    # 6. Thick twist of red wool wound onto the spindle (x=5..11, y=8..14)
    wool_mask = set()
    for y in range(8, 15):
        for x in range(5, 12):
            d = ((x - 8.0) / 3.8) ** 2 + ((y - 11.0) / 3.4) ** 2
            if d <= 1.0:
                wool_mask.add((x, y))

    for (x, y) in wool_mask:
        if cv.is_border(wool_mask, x, y):
            cv.px(x, y, rd[0])
        else:
            # 3/4 top-left lit volume + diagonal twisted roving ridges
            twist = 1 if ((x + y) % 2 == 0) else 0
            if y == 9:
                idx = min(5, 4 + twist)
            elif y == 10:
                idx = 3 + twist
            elif y == 11:
                idx = 2 + twist
            else:
                idx = 1 + twist
            if x >= 10:
                idx = max(1, idx - 1)
            cv.px(x, y, rd[idx])

    # Red yarn thread feeding from twist toward wheel direction
    cv.px(9, 7, rd[3])
    cv.px(10, 7, rd[4])
    cv.px(11, 8, rd[3])

    # 7. Foreground snow drift lip overlapping submerged wheel & leg base
    snow_lip = [
        (16, 20, cw[4]), (17, 19, wh[6]), (18, 19, wh[6]), (19, 20, cw[5]),
        (20, 20, cw[5]), (21, 20, cw[4]), (22, 20, cw[4]), (23, 20, cw[3]),
        (24, 20, cw[3]), (25, 20, cw[3]), (26, 19, cw[4]), (27, 19, cw[3]),
        (28, 20, cw[2]), (17, 20, cw[5]), (18, 20, cw[4]), (26, 20, cw[2]),
        (6, 21, wh[6]), (7, 21, cw[5]), (8, 21, cw[4]), (9, 21, cw[3]),
    ]
    for (sx, sy, sc) in snow_lip:
        cv.px(sx, sy, sc)

    # 8. Thick white snow rim cap resting atop the darkwood wheel's upper arc (x=15..28, y=1..8)
    cap_mask = set()
    for x in range(15, 28):
        # Upper arc curve of wheel
        dx = (x - 21.3) / 6.6
        if abs(dx) <= 1.0:
            y_arc = 5.6 - 3.6 * math.sqrt(max(0.0, 1.0 - dx * dx))
            yt = int(round(y_arc))
            yb = yt + (3 if abs(dx) < 0.65 else 2)
            for y in range(yt, yb + 1):
                cap_mask.add((x, y))

    for (x, y) in cap_mask:
        if cv.is_border(cap_mask, x, y):
            # Soft dark snow outline on top/sides, cool mid-shadow where sitting on darkwood
            if (x, y + 1) not in cap_mask and y >= 5:
                cv.px(x, y, cw[1] if x > 21 else cw[2])
            else:
                cv.px(x, y, cw[0])
        else:
            if x <= 21 and (x, y - 1) in cap_mask and (x, y - 2) not in cap_mask:
                cv.px(x, y, wh[6])
            elif x <= 23:
                cv.px(x, y, cw[5])
            else:
                cv.px(x, y, cw[3])

    # Extra crisp top-left snow cap gleams
    for (gx, gy) in [(18, 3), (19, 3), (20, 3), (21, 3), (17, 4), (22, 3)]:
        if (gx, gy) in cap_mask and not cv.is_border(cap_mask, gx, gy):
            cv.px(gx, gy, wh[6])

    return cv.img


def draw_frosted_rhubarb_bell():
    """id: fa-frosted-rhubarb-bell (32x32)
    A tall terracotta garden cloche has a white snow cap on its knob
    and a chipped front rim exposing two folded pink rhubarb shoots.
    """
    cv = SpriteCanvas(32, 32)
    br = RAMP["brick"]
    ak = RAMP["aka"]
    cw = RAMP["coolwhite"]
    wh = RAMP["white"]
    pk = RAMP["pink"]
    so = RAMP["soil"]
    ik = RAMP["ink"]
    tl = RAMP["tile"]
    cr = RAMP["cream"]
    sw = RAMP["straw"]

    # 1. Soft opaque contact shadow under frosted soil & cloche base
    for y in range(24, 31):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.6) ** 2 + ((y - 26.8) / 3.8) ** 2
            if d <= 1.0:
                cv.px(x, y, tl[0] if y >= 29 else br[0])

    # 2. Frosted snow & dark winter soil ring around the cloche base
    ground_mask = set()
    for y in range(22, 30):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 25.8) / 3.8) ** 2
            if d <= 1.0:
                ground_mask.add((x, y))

    for (x, y) in ground_mask:
        if cv.is_border(ground_mask, x, y):
            cv.px(x, y, br[0] if (10 <= x <= 21 and y >= 28) else cw[0])
        else:
            if 10 <= x <= 21 and y >= 25:
                # Dark garden soil right in front of the chipped opening
                cv.px(x, y, so[1] if (x + y) % 3 == 0 else so[0])
            else:
                if x < 11:
                    cv.px(x, y, wh[6] if y <= 25 else cw[4])
                elif x < 16:
                    cv.px(x, y, cw[3])
                else:
                    cv.px(x, y, cw[2] if y <= 26 else cw[1])

    # 3. Tall Terracotta Garden Cloche (bell dome + 3/4 collar ring + flared bottom rim)
    bell_mask = set()
    bell_hw = {}
    for y in range(5, 29):
        if y <= 12:
            # Smooth 3/4 rounded dome top
            t = (12.5 - y) / 7.8
            hw = 8.4 * math.sqrt(max(0.0, 1.0 - t * t))
        elif y <= 23:
            # Gently flaring tall bell wall
            hw = 8.4 + (y - 12) * 0.10
        else:
            # Flared rolled bottom rim
            hw = 10.4

        bell_hw[y] = hw
        for x in range(5, 27):
            if y <= 23:
                if abs(x - 15.5) <= hw:
                    bell_mask.add((x, y))
            else:
                # 3/4 elliptical bottom rim
                d_rim = ((x - 15.5) / 10.4) ** 2 + ((y - 24.4) / 3.8) ** 2
                if d_rim <= 1.0:
                    bell_mask.add((x, y))

    for (x, y) in bell_mask:
        if cv.is_border(bell_mask, x, y):
            cv.px(x, y, br[0])
            continue

        hw = max(3.0, bell_hw.get(y, 8.8))
        nx = (x - 15.5) / hw
        # Top-left directional lighting across 3/4 dome & cylinder
        ny = (y - 13.0) / 8.0 if y <= 13 else 0.15
        light = -nx * 0.72 - ny * 0.55

        # 3/4 decorative raised terracotta rib curving across upper body
        y_rib = 12.2 + 2.4 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.8) ** 2))
        rib_delta = y - y_rib
        if -0.7 <= rib_delta <= 0.4:
            light += 0.35
        elif 0.4 < rib_delta <= 1.4:
            light -= 0.32

        # Rolled bottom rim highlight & shadow on intact left/right sides
        y_rim_top = 22.8 + 2.4 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.2) ** 2))
        if abs(y - y_rim_top) <= 0.65:
            light += 0.32
        elif y > y_rim_top + 1.4:
            light -= 0.28

        if light > 0.62:
            col = br[6]
        elif light > 0.25:
            col = br[5]
        elif light > -0.15:
            col = br[4]
        elif light > -0.52:
            col = br[3]
        elif light > -0.82:
            col = br[2]
        else:
            col = br[1]

        cv.px(x, y, col)

    # Frost patches clinging to left upper dome shoulder & intact flared rim sides
    for (fx, fy, fc) in [
        (8, 9, wh[6]), (9, 9, cw[5]), (8, 10, cw[4]), (10, 9, cw[3]),
        (6, 24, wh[6]), (7, 25, cw[5]), (8, 25, cw[4]), (7, 26, cw[3]),
        (23, 25, cw[3]), (24, 25, cw[2]), (23, 26, cw[2]),
    ]:
        if (fx, fy) in bell_mask and not cv.is_border(bell_mask, fx, fy):
            cv.px(fx, fy, fc)

    # 4. Terracotta top knob + plump white snow cap on the knob (x=11..20, y=1..8)
    # Shadow of knob on dome top-right
    for (sx, sy) in [(17, 7), (18, 7), (19, 7), (18, 8), (19, 8)]:
        cv.px(sx, sy, br[2])

    # Visible terracotta knob neck underneath snow cap
    for x in range(12, 20):
        cv.px(x, 6, br[0] if x in (12, 19) else (br[5] if x <= 14 else (br[4] if x <= 16 else br[2])))
    for x in range(13, 19):
        cv.px(x, 7, br[2] if x >= 16 else br[3])

    # White snow cap perched on knob
    knob_snow = set()
    for y in range(1, 7):
        for x in range(11, 21):
            d = ((x - 15.5) / 4.7) ** 2 + ((y - 3.7) / 2.6) ** 2
            if d <= 1.0 and y <= 5:
                knob_snow.add((x, y))
    knob_snow.update([(13, 6), (14, 6), (17, 6)])

    for (x, y) in knob_snow:
        if cv.is_border(knob_snow, x, y):
            if y >= 5 and (x, y + 1) not in knob_snow:
                cv.px(x, y, cw[2] if x <= 15 else cw[1])
            else:
                cv.px(x, y, cw[0])
        else:
            if x <= 15 and y <= 3:
                cv.px(x, y, wh[6])
            elif x <= 17 and y <= 4:
                cv.px(x, y, cw[5])
            else:
                cv.px(x, y, cw[3])
    cv.px(13, 2, wh[6])
    cv.px(14, 2, wh[6])
    cv.px(15, 2, wh[5])

    # 5. Jagged chipped front rim cavity exposing dark interior & broken clay wall thickness
    chip_spans = {
        17: (15, 16),
        18: (13, 18),
        19: (12, 19),
        20: (11, 19),
        21: (11, 20),
        22: (11, 20),
        23: (11, 20),
        24: (10, 20),
        25: (10, 20),
        26: (10, 20),
        27: (10, 20),
    }

    for y, (xl, xr) in chip_spans.items():
        # Left dark fracture outline & overhang shadow
        cv.px(xl - 1, y, br[0])
        # Right 3D broken clay fracture wall thickness (faces top-left light!) + outer dark outline
        cv.px(xr + 1, y, ak[6] if y <= 23 else br[6])
        cv.px(xr + 2, y, br[0])
        # Dark hollow cavity & rich soil floor inside the cloche
        for x in range(xl, xr + 1):
            if y >= 26:
                cv.px(x, y, so[1] if (x + y) % 2 == 0 else so[0])
            elif y == 25:
                cv.px(x, y, so[0])
            else:
                cv.px(x, y, ik[0])

    # Top fracture apex outline
    for x in range(13, 19):
        if x in (15, 16):
            cv.px(x, 16, br[0])
        elif x in (13, 14):
            cv.px(x, 17, br[0])
        elif x in (17, 18):
            cv.px(x, 17, ak[6])
            cv.px(x, 16, br[0])
    cv.px(12, 18, br[0])
    cv.px(19, 18, ak[6])
    cv.px(20, 18, br[0])
    cv.px(10, 28, so[0])
    cv.px(21, 28, so[0])

    # 6. Two folded pink rhubarb shoots rising side-by-side inside the chipped opening
    # Shoot 1 (Left folded pink rhubarb shoot, x=11..14, y=19..26)
    left_shoot = [
        # Dark outer separation/outline inside hollow
        (11, 20, pk[0]), (11, 21, pk[0]), (11, 22, pk[0]), (11, 23, pk[0]),
        (11, 24, pk[0]), (11, 25, pk[0]),
        # Plump folded arch top (y=19..20)
        (12, 19, pk[5]), (13, 19, pk[5]), (14, 19, pk[3]),
        (12, 20, pk[4]), (13, 20, pk[4]), (14, 20, pk[3]),
        # Main rising pink stalk on left (x=12..13) + inner fold crease + tucked tip (x=14)
        (12, 21, pk[4]), (13, 21, pk[1]), (14, 21, pk[3]),
        (12, 22, pk[3]), (13, 22, pk[1]), (14, 22, pk[2]),
        (12, 23, pk[3]), (13, 23, pk[2]), (14, 23, cr[5]),  # pale forced leaf tip
        (12, 24, pk[3]), (13, 24, pk[2]), (14, 24, sw[3]),
        (12, 25, pk[2]), (13, 25, pk[1]),
        (12, 26, pk[2]), (13, 26, pk[1]),
    ]
    for (rx, ry, rc) in left_shoot:
        cv.px(rx, ry, rc)

    # Shoot 2 (Right folded pink rhubarb shoot, slightly taller, x=16..19, y=18..26)
    right_shoot = [
        # Plump folded arch top (y=18..19)
        (17, 18, pk[5]), (18, 18, pk[5]), (19, 18, pk[2]),
        (16, 19, pk[4]), (17, 19, pk[4]), (18, 19, pk[3]), (19, 19, pk[2]),
        # Tucked left tip (x=16) + dark inner fold crease (x=17) + rising main stalk (x=18..19)
        (16, 20, pk[3]), (17, 20, pk[1]), (18, 20, pk[4]), (19, 20, pk[2]),
        (16, 21, pk[2]), (17, 21, pk[1]), (18, 21, pk[3]), (19, 21, pk[2]),
        (16, 22, cr[5]), (17, 22, pk[0]), (18, 22, pk[3]), (19, 22, pk[2]),  # pale leaf tip at (16,22)
        (16, 23, sw[3]), (17, 23, pk[2]), (18, 23, pk[3]), (19, 23, pk[1]),
        (17, 24, pk[2]), (18, 24, pk[3]), (19, 24, pk[1]),
        (17, 25, pk[1]), (18, 25, pk[2]), (19, 25, pk[1]),
        (17, 26, pk[1]), (18, 26, pk[2]),
    ]
    for (rx, ry, rc) in right_shoot:
        cv.px(rx, ry, rc)

    return cv.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-frozen-trousers-washtub": draw_frozen_shirt(),
        "fa-snowbound-spinning-wheel": draw_snowbound_spinning_wheel(),
        "fa-frosted-rhubarb-bell": draw_frosted_rhubarb_bell(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()