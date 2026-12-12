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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {
    name: [hex_to_rgb(c) + (255,) for c in colors]
    for name, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for colors in PALETTE_HEX.values() for c in colors}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def draw_blackberry_dye_skein():
    """32x16 px: Heavy oval hank of yarn twisted on the floor, cream loop at one end, deep mulberry loop at the other."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Envelope (y_top, y_bot) across x = 1..30 forming a plump figure-8 twisted oval hank
    bounds = {
        1: (6, 9),
        2: (4, 11),
        3: (3, 12),
        4: (3, 12),
        5: (3, 12),
        6: (3, 12),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (4, 11),
        11: (4, 11),
        12: (3, 12),
        13: (3, 12),
        14: (2, 12),
        15: (2, 12),
        16: (2, 12),
        17: (2, 12),
        18: (3, 12),
        19: (3, 12),
        20: (4, 11),
        21: (4, 11),
        22: (3, 12),
        23: (3, 12),
        24: (3, 12),
        25: (3, 12),
        26: (3, 12),
        27: (3, 12),
        28: (3, 12),
        29: (4, 11),
        30: (6, 9),
    }

    # Soft opaque contact shadow under the twisted hank
    draw.rectangle([3, 13, 28, 13], fill=PAL["pavement"][0])
    for x in range(2, 30):
        _, yb = bounds[x]
        px(img, x, yb + 1, PAL["ink"][0] if 6 <= x <= 27 else PAL["pavement"][0])
        if 4 <= x <= 9 or 13 <= x <= 18 or 22 <= x <= 27:
            px(img, x, yb + 2, PAL["pavement"][0])

    # Dye transition ramps (7 shades each: 0=outline, 1..6=dark to highlight)
    ramps = [
        # 0: Undyed rich cream wool
        [
            PAL["cream"][0],
            PAL["cream"][1],
            PAL["cream"][2],
            PAL["cream"][3],
            PAL["cream"][4],
            PAL["cream"][5],
            PAL["cream"][6],
        ],
        # 1: Wicking pale berry blush
        [
            PAL["kinari"][0],
            PAL["kinari"][1],
            PAL["pink"][2],
            PAL["pink"][3],
            PAL["pink"][4],
            PAL["pink"][5],
            PAL["cream"][5],
        ],
        # 2: Mid boysenberry transition
        [
            PAL["pink"][0],
            PAL["rooftile"][1],
            PAL["pink"][1],
            PAL["pink"][2],
            PAL["pink"][3],
            PAL["pink"][4],
            PAL["pink"][5],
        ],
        # 3: Rich mulberry dye
        [
            PAL["rooftile"][0],
            PAL["pink"][0],
            PAL["rooftile"][1],
            PAL["pink"][1],
            PAL["pink"][2],
            PAL["pink"][3],
            PAL["pink"][4],
        ],
        # 4: Deep blackberry-mulberry saturated end
        [
            PAL["ink"][0],
            PAL["rooftile"][0],
            PAL["pink"][0],
            PAL["brick"][1],
            PAL["rooftile"][1],
            PAL["pink"][1],
            PAL["pink"][2],
        ],
    ]

    def get_ramp(x, y):
        t = x + (y - 7) * 0.35
        if t < 11.4:
            return ramps[0]
        if t < 13.6:
            return ramps[1]
        if t < 16.2:
            return ramps[2]
        if t < 19.6:
            return ramps[3]
        return ramps[4]

    mask = {(x, y) for x, (yt, yb) in bounds.items() for y in range(yt, yb + 1)}

    for x, (yt, yb) in bounds.items():
        for y in range(yt, yb + 1):
            ramp = get_ramp(x, y)
            is_edge = any(
                (x + dx, y + dy) not in mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                # Material-matched dark outline, slightly softer on top-left lit cream edge
                if x <= 10 and y == yt and 3 <= x <= 8:
                    px(img, x, y, PAL["cream"][1])
                else:
                    px(img, x, y, ramp[0])
                continue

            # Center twisted rope geometry (x = 9..22)
            if 9 <= x <= 21:
                yc_front = 4.4 + (x - 9) * 0.38
                dist = y - yc_front
                strand_mod = 1 if (x + y * 2) % 3 == 0 else (-1 if (x + y * 2) % 3 == 2 else 0)

                if -2.1 <= dist <= 2.1:
                    # Front over-crossing thick yarn bundle
                    if dist < -0.9:
                        idx = 6
                    elif dist < 0.2:
                        idx = 5
                    elif dist < 1.2:
                        idx = 4
                    else:
                        idx = 2
                    idx = max(1, min(6, idx + strand_mod))
                    px(img, x, y, ramp[idx])
                elif 2.1 < dist <= 3.2 and x <= 18:
                    # Overlap crease cast onto lower-left under-bundle
                    px(img, x, y, ramp[0] if dist < 2.7 else ramp[1])
                elif -3.2 <= dist < -2.1 and x >= 11:
                    # Overlap crease between front bundle and upper-right arching bundle
                    px(img, x, y, ramp[1])
                elif dist < -3.2:
                    # Upper-right arching bundle (3/4 top plane)
                    idx = 5 if y <= yt + 2 else 4
                    idx = max(2, min(6, idx + ((x - y) % 2)))
                    px(img, x, y, ramp[idx])
                else:
                    # Lower-left tucking bundle (front shaded face)
                    idx = 3 if y <= 9 else 2
                    idx = max(1, min(4, idx + ((x - y) % 2 - 1)))
                    px(img, x, y, ramp[idx])
            else:
                # Plump looped ends: left cream loop (x < 9) & right mulberry loop (x > 21)
                ply = 1 if (x - y) % 3 == 0 else (0 if (x - y) % 3 == 1 else -1)
                if y <= 5:
                    # 3/4 visible top plane of yarn loop
                    base = 6 if y == 4 else 5
                    if x >= 27:
                        base -= 1
                elif y <= 7:
                    base = 4
                elif y == 8:
                    # Upper crest of front-facing loop coil catching top-left light
                    base = 5 if x < 12 or 22 <= x <= 26 else 4
                elif y <= 10:
                    base = 3 if y == 9 else 2
                else:
                    base = 1
                idx = max(1, min(6, base + ply))
                px(img, x, y, ramp[idx])

    # Carve left cream loop eyelet hollow so the loop opening reads unmistakably at 1x
    px(img, 5, 6, PAL["cream"][0])
    px(img, 6, 6, PAL["cream"][0])
    px(img, 7, 6, PAL["cream"][1])
    px(img, 4, 7, PAL["cream"][1])
    px(img, 5, 7, PAL["cream"][0])
    px(img, 6, 7, PAL["cream"][1])
    # Top-left bright wool highlights around left loop
    px(img, 4, 4, PAL["cream"][6])
    px(img, 5, 4, PAL["cream"][6])
    px(img, 6, 4, PAL["cream"][6])
    px(img, 5, 8, PAL["cream"][5])
    px(img, 6, 8, PAL["cream"][5])

    # Carve right deep mulberry loop eyelet hollow + lustrous berry sheen
    px(img, 24, 6, PAL["ink"][0])
    px(img, 25, 6, PAL["ink"][0])
    px(img, 26, 6, PAL["rooftile"][0])
    px(img, 25, 7, PAL["rooftile"][0])
    px(img, 26, 7, PAL["ink"][0])
    px(img, 27, 7, PAL["rooftile"][0])
    # Lustrous mulberry top-left loop highlights
    px(img, 23, 4, PAL["pink"][3])
    px(img, 24, 4, PAL["pink"][3])
    px(img, 25, 4, PAL["pink"][2])
    px(img, 24, 5, PAL["pink"][2])
    px(img, 24, 8, PAL["pink"][2])
    px(img, 25, 8, PAL["pink"][2])

    return img


def draw_honeycomb_wax_pail():
    """32x32 px: Two broad slabs of golden honeycomb lean out of a copper pail, lowered handle crossing dark orange front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under pail base
    for y in range(25, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.2
            ny = (y - 27.8) / 2.8
            d = nx * nx + ny * ny
            if d <= 1.0:
                px(img, x, y, PAL["ink"][0] if d < 0.68 else PAL["pavement"][0])

    # 2. Copper pail back open rim & dark honey-filled interior (top ellipse centered at 15.5, 12.5)
    for y in range(8, 17):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.5
            ny = (y - 12.5) / 3.8
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.80:
                    # Back rim outline & inner bevel
                    if y <= 10:
                        px(img, x, y, PAL["orange"][0] if d >= 0.90 else PAL["orange"][3])
                    else:
                        px(img, x, y, PAL["orange"][0])
                else:
                    # Dark interior copper wall & amber liquid honey pool
                    if y >= 12:
                        px(img, x, y, PAL["yellow"][1] if (x + y) % 3 else PAL["orange"][2])
                    else:
                        px(img, x, y, PAL["floorwood"][0] if x < 16 else PAL["orange"][0])

    def honeycomb_cell_color(cx, cy, right_shade=False):
        # 6x3 staggered honeycomb cell matrix: 2x2 golden-amber pits framed by 1px beeswax walls
        mx = cx % 6
        my = cy % 3
        if mx in (1, 2) and my == 1:
            return PAL["orange"][2]
        if mx in (1, 2) and my == 2:
            return PAL["yellow"][1] if right_shade else PAL["yellow"][2]
        if mx in (4, 5) and my == 2:
            return PAL["orange"][2]
        if mx in (4, 5) and my == 0:
            return PAL["yellow"][1] if right_shade else PAL["yellow"][2]
        # Beeswax cell ridges
        if right_shade:
            return PAL["yellow"][3]
        if (mx == 0 and my == 1) or (mx == 3 and my == 2):
            return PAL["yellow"][5]
        return PAL["yellow"][4]

    # 3. Slab 1: Broad back-left golden honeycomb slab leaning slightly left (x ~ 6..18, y = 1..15)
    for y in range(1, 16):
        xl = int(round(6.0 + (y - 1) * 0.07))
        xr = int(round(18.0 + (y - 1) * 0.07))
        for x in range(xl, xr + 1):
            if y == 1 and (x == xl or x == xr):
                continue
            is_top_out = (y == 1) or (y == 2 and (x == xl or x == xr))
            if is_top_out or x == xl or x == xr:
                px(img, x, y, PAL["yellow"][0])
            elif y <= 3:
                # 3/4 visible top beeswax cap plane
                px(img, x, y, PAL["yellow"][5] if x < xr - 2 else PAL["yellow"][4])
            elif x == xl + 1:
                # 3/4 left thickness plane catching top-left light
                px(img, x, y, PAL["yellow"][5] if y < 9 else PAL["yellow"][4])
            elif x == xl + 2:
                px(img, x, y, PAL["yellow"][3])
            elif y == 4 or x == xr - 1:
                px(img, x, y, PAL["yellow"][4] if y == 4 else PAL["yellow"][3])
            else:
                px(img, x, y, honeycomb_cell_color(x, y, right_shade=(x >= xr - 3)))

    # Cast shadow from overlapping front-right slab onto back-left slab
    for y in range(4, 16):
        xs = int(round(14.0 - (y - 3) * 0.07)) - 1
        if img.getpixel((xs, y))[3] == 255:
            px(img, xs, y, PAL["yellow"][0] if y < 7 else PAL["orange"][2])

    # 4. Slab 2: Broad front-right golden honeycomb slab leaning right (x ~ 13..26, y = 3..16)
    for y in range(3, 17):
        xl = int(round(14.0 - (y - 3) * 0.07))
        xr = int(round(26.0 - (y - 3) * 0.07))
        for x in range(xl, xr + 1):
            if y == 3 and (x == xl or x == xr):
                continue
            is_top_out = (y == 3) or (y == 4 and (x == xl or x == xr))
            if is_top_out or x == xl or x == xr:
                px(img, x, y, PAL["yellow"][0])
            elif y <= 5:
                # 3/4 visible top beeswax plane
                px(img, x, y, PAL["yellow"][5] if x < xr - 3 else PAL["yellow"][4])
            elif x == xl + 1:
                # 3/4 left side thickness plane
                px(img, x, y, PAL["yellow"][5] if y < 11 else PAL["yellow"][4])
            elif x == xl + 2:
                px(img, x, y, PAL["yellow"][3])
            elif y == 6 or x == xr - 1:
                px(img, x, y, PAL["yellow"][4] if y == 6 else PAL["yellow"][2])
            else:
                px(img, x, y, honeycomb_cell_color(x + 2, y + 1, right_shade=(x >= xr - 3)))

    # 5. Tapered copper pail front body & rolled rim (y = 12..29)
    pail_pixels = set()
    front_rim_y = {}
    bot_curve_y = {}

    for x in range(4, 28):
        dx_top = (x - 15.5) / 11.5
        if abs(dx_top) <= 1.0:
            front_rim_y[x] = int(
                round(12.5 + 3.8 * math.sqrt(max(0.0, 1.0 - dx_top * dx_top)))
            )

    for y in range(12, 30):
        t = max(0.0, min(1.0, (y - 12.5) / (26.2 - 12.5)))
        hw = 11.5 - (11.5 - 8.4) * t
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            dx_bot = (x - 15.5) / 8.4
            if y > 26.2:
                if abs(dx_bot) > 1.0:
                    continue
                ymax = int(
                    round(26.2 + 2.8 * math.sqrt(max(0.0, 1.0 - dx_bot * dx_bot)))
                )
                if y > ymax:
                    continue
            if x in front_rim_y and y >= front_rim_y[x] - 1:
                pail_pixels.add((x, y))
                bot_curve_y[x] = max(bot_curve_y.get(x, y), y)

    for x, y in sorted(pail_pixels):
        t = max(0.0, min(1.0, (y - 12.5) / (26.2 - 12.5)))
        hw = 11.5 - (11.5 - 8.4) * t
        u = (x - 15.5) / hw
        y_rim = front_rim_y[x]
        y_bot = bot_curve_y[x]

        is_side_out = ((x - 1, y) not in pail_pixels and x < 15) or (
            (x + 1, y) not in pail_pixels and x > 15
        )
        if is_side_out or y == y_bot:
            px(img, x, y, PAL["orange"][0])
            continue

        # Inner dark rim edge pressing against golden honeycomb for crisp separation
        if y == y_rim - 1:
            px(img, x, y, PAL["orange"][0])
            continue

        # Base cylindrical dark-orange copper shading
        if u < -0.74:
            shade = 1
        elif u < -0.50:
            shade = 3
        elif u < -0.24:
            shade = 5 if -0.40 <= u <= -0.30 else 4
        elif u < 0.14:
            shade = 3
        elif u < 0.48:
            shade = 2
        elif u < 0.76:
            shade = 1
        else:
            shade = 0

        # Rolled top rim highlight & neck groove, plus lower hammered copper rib
        if y == y_rim:
            shade = min(5, shade + 1)
        elif y == y_rim + 1 and shade == 0:
            shade = 1
        elif y == y_rim + 2:
            shade = max(0, shade - 1)
        elif y == y_bot - 4:
            shade = min(5, shade + 1)
        elif y == y_bot - 3:
            shade = max(0, shade - 1)

        if shade == 0 and u >= 0.76 and y < y_bot - 1:
            px(img, x, y, PAL["floorwood"][1])
        else:
            px(img, x, y, PAL["orange"][shade])

    # Small golden honey drip trickling over the upper right copper rim
    px(img, 20, 15, PAL["yellow"][5])
    px(img, 20, 16, PAL["yellow"][4])
    px(img, 20, 17, PAL["yellow"][3])
    px(img, 20, 18, PAL["orange"][3])
    px(img, 21, 16, PAL["yellow"][3])

    # 6. Side handle lugs (ears) & lowered steel bail handle crossing the dark orange front
    # Left lug (x = 3..5, y = 12..15)
    for lx in range(3, 6):
        for ly in range(12, 16):
            if lx == 3 or ly in (12, 15) or (lx == 5 and ly == 12):
                px(img, lx, ly, PAL["steel"][0])
            else:
                px(img, lx, ly, PAL["steel"][5] if (lx, ly) == (4, 13) else PAL["steel"][3])

    # Right lug (x = 26..28, y = 12..15)
    for rx in range(26, 29):
        for ry in range(12, 16):
            if rx == 28 or ry in (12, 15):
                px(img, rx, ry, PAL["steel"][0])
            else:
                px(img, rx, ry, PAL["steel"][4] if (rx, ry) == (27, 13) else PAL["steel"][2])

    # Compute lowered handle path across x = 4..27
    handle_y = {}
    for x in range(4, 28):
        dx = (x - 15.5) / 11.5
        handle_y[x] = int(round(13.8 + 9.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    # Cast shadow of lowered handle onto the dark orange copper front
    for x in range(5, 27):
        sy = handle_y[x] + 2 + (1 if 13 <= x <= 18 else 0)
        if (x + 1, sy) in pail_pixels:
            px(img, x + 1, sy, PAL["floorwood"][0])

    # Draw handle outlines first (steel[0]), then metallic core & central bail grip
    for x in range(4, 28):
        hy = handle_y[x]
        if 13 <= x <= 18:
            vline(img, x, hy - 1, hy + 2, PAL["steel"][0])
        else:
            vline(img, x, hy - 1, hy + 1, PAL["steel"][0])
            if x > 4 and abs(handle_y[x] - handle_y[x - 1]) > 1:
                y_mid = (handle_y[x] + handle_y[x - 1]) // 2
                vline(img, x if x < 16 else x - 1, y_mid - 1, y_mid + 1, PAL["steel"][0])

    for x in range(4, 28):
        hy = handle_y[x]
        if 13 <= x <= 18:
            # Central turned grip sleeve crossing front center
            px(img, x, hy, PAL["steel"][6] if x <= 15 else PAL["steel"][5])
            px(img, x, hy + 1, PAL["steel"][3] if x <= 15 else PAL["steel"][2])
        else:
            core = PAL["steel"][5] if x < 13 else (PAL["steel"][4] if x < 22 else PAL["steel"][3])
            px(img, x, hy, core)
            if x > 4 and abs(handle_y[x] - handle_y[x - 1]) > 1:
                y_mid = (handle_y[x] + handle_y[x - 1]) // 2
                px(img, x if x < 16 else x - 1, y_mid, core)

    return img


def draw_potion_bottle_bolster():
    """32x16 px: Broad cobalt flask sideways in a plum quilted bolster, cork projecting beyond one raised cushion end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Opaque ground contact shadow under the bolster
    hline(img, 2, 24, 14, PAL["ink"][0])
    px(img, 1, 13, PAL["pavement"][0])
    px(img, 25, 13, PAL["pavement"][0])
    px(img, 25, 14, PAL["pavement"][0])
    hline(img, 4, 22, 15, PAL["pavement"][0])
    hline(img, 7, 19, 15, PAL["ink"][0])

    # 2. Back lobe of right raised cushion end (x = 19..24, y = 2..5) rising behind the bottle neck
    right_back = {
        19: (3, 5),
        20: (2, 5),
        21: (2, 5),
        22: (2, 5),
        23: (2, 5),
        24: (3, 5),
    }
    for x, (yt, yb) in right_back.items():
        for y in range(yt, yb + 1):
            if y == yt or x == 24:
                px(img, x, y, PAL["rooftile"][0])
            elif y == 3:
                px(img, x, y, PAL["pink"][3] if x in (20, 21) else PAL["pink"][2])
            else:
                px(img, x, y, PAL["rooftile"][0] if (x == 22 and y == 4) else PAL["pink"][1])

    # 3. Broad cobalt glass flask lying sideways (belly x = 6..18, neck x = 19..23, flared lip x = 24..25)
    flask_bounds = {
        6: (4, 8),
        7: (2, 9),
        8: (1, 10),
        9: (1, 10),
        10: (1, 10),
        11: (1, 10),
        12: (1, 10),
        13: (1, 10),
        14: (1, 10),
        15: (1, 10),
        16: (1, 10),
        17: (2, 9),
        18: (3, 9),
        19: (4, 8),
        20: (4, 8),
        21: (4, 8),
        22: (4, 8),
        23: (4, 8),
        24: (3, 9),
        25: (3, 9),
    }
    flask_mask = {
        (x, y) for x, (yt, yb) in flask_bounds.items() for y in range(yt, yb + 1)
    }

    for x, (yt, yb) in flask_bounds.items():
        for y in range(yt, yb + 1):
            is_edge = any(
                (x + dx, y + dy) not in flask_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                px(img, x, y, PAL["blue"][0])
                continue

            if x <= 18:
                # Broad bulbous cobalt belly with 3/4 top plane & sideways liquid meniscus
                if y == 2:
                    px(img, x, y, PAL["blue"][5] if 9 <= x <= 14 else PAL["blue"][4])
                elif y == 3:
                    px(img, x, y, PAL["blue"][5] if 8 <= x <= 13 else PAL["blue"][4])
                elif y == 4:
                    px(img, x, y, PAL["blue"][4] if x <= 14 else PAL["blue"][3])
                elif y == 5:
                    # Horizontal potion liquid surface inside sideways flask
                    px(img, x, y, PAL["blue"][4] if 9 <= x <= 13 else PAL["blue"][3])
                elif y == 6:
                    px(img, x, y, PAL["blue"][2] if x <= 15 else PAL["blue"][1])
                elif y == 7:
                    px(img, x, y, PAL["blue"][2] if 8 <= x <= 10 else PAL["blue"][1])
                else:
                    # Refracted cobalt glow near bottom glass wall
                    px(img, x, y, PAL["blue"][3] if 10 <= x <= 14 else PAL["blue"][2])
            elif x <= 23:
                # Narrow cylindrical cobalt neck
                if y == 5:
                    px(img, x, y, PAL["blue"][5] if x in (20, 21) else PAL["blue"][4])
                elif y == 6:
                    px(img, x, y, PAL["blue"][3] if x <= 21 else PAL["blue"][2])
                else:
                    px(img, x, y, PAL["blue"][1])
            else:
                # Flared thick cobalt glass mouth collar (x = 24..25)
                if y == 4:
                    px(img, x, y, PAL["glass"][6] if x == 24 else PAL["blue"][4])
                elif y == 5:
                    px(img, x, y, PAL["blue"][5] if x == 24 else PAL["blue"][3])
                elif y == 6:
                    px(img, x, y, PAL["blue"][3] if x == 24 else PAL["blue"][2])
                else:
                    px(img, x, y, PAL["blue"][1])

    # Crisp top-left glass specular window highlights on broad cobalt flask
    px(img, 10, 2, PAL["white"][6])
    px(img, 11, 2, PAL["white"][6])
    px(img, 12, 2, PAL["glass"][6])
    px(img, 13, 2, PAL["glass"][6])
    px(img, 9, 3, PAL["glass"][6])
    px(img, 10, 3, PAL["white"][6])
    px(img, 11, 3, PAL["glass"][6])

    # 4. Projecting cork stopper (x = 26..30, y = 4..8) extending beyond the right raised cushion end
    hline(img, 26, 29, 4, PAL["wood"][1])
    hline(img, 26, 29, 8, PAL["wood"][0])
    vline(img, 30, 5, 7, PAL["wood"][0])
    # Cork 3/4 lit top plane (y = 5)
    px(img, 26, 5, PAL["cedar"][6])
    px(img, 27, 5, PAL["cedar"][6])
    px(img, 28, 5, PAL["cedar"][5])
    px(img, 29, 5, PAL["cedar"][4])
    # Cork textured front face (y = 6..7)
    px(img, 26, 6, PAL["cedar"][4])
    px(img, 27, 6, PAL["cedar"][2])  # natural cork grain pore
    px(img, 28, 6, PAL["cedar"][4])
    px(img, 29, 6, PAL["cedar"][3])
    px(img, 26, 7, PAL["cedar"][2])
    px(img, 27, 7, PAL["cedar"][2])
    px(img, 28, 7, PAL["cedar"][1])
    px(img, 29, 7, PAL["cedar"][1])

    # 5. Plum quilted bolster front cradle & two raised cushion ends hugging the sideways flask
    bolster_front = {
        # Left raised cushion end (x = 1..7)
        1: (5, 11),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (2, 13),
        6: (3, 13),
        7: (6, 13),
        # Center dipped quilted saddle hugging lower belly of cobalt flask (x = 8..18)
        8: (8, 14),
        9: (8, 14),
        10: (9, 14),
        11: (9, 14),
        12: (9, 14),
        13: (9, 14),
        14: (9, 14),
        15: (9, 14),
        16: (9, 14),
        17: (8, 14),
        18: (8, 14),
        # Right raised cushion end front lobe rising around the flask neck (x = 19..24)
        19: (7, 13),
        20: (7, 13),
        21: (7, 13),
        22: (7, 13),
        23: (8, 13),
        24: (8, 12),
    }
    bolster_mask = {
        (x, y) for x, (yt, yb) in bolster_front.items() for y in range(yt, yb + 1)
    }

    for x, (yt, yb) in bolster_front.items():
        for y in range(yt, yb + 1):
            is_left_out = (x - 1, y) not in bolster_mask and x <= 6
            is_right_out = (x + 1, y) not in bolster_mask and x >= 19
            is_bot_out = y == yb
            is_free_top = (y == yt) and ((x, y - 1) not in flask_mask) and (
                x <= 6 or x >= 23
            )

            if is_bot_out or (is_right_out and y >= 9) or (is_left_out and y >= 9):
                px(img, x, y, PAL["ink"][0])
                continue
            if is_free_top or is_left_out or is_right_out:
                px(img, x, y, PAL["rooftile"][0])
                continue

            # Dark contact seam on glass just above the plush bolster lip
            if y == yt and (x, y - 1) in flask_mask:
                px(img, x, y - 1, PAL["blue"][0])

            # Diamond quilting stitch lattice across front & raised bolster ends
            is_stitch = ((x + y) % 4 == 0 or (x - y) % 4 == 1) and (y > yt) and (y < yb - 1)

            if x <= 6:
                # Left raised cushion end: clear 3/4 top plane (y = 3..5) & quilted front roll
                if y <= 5:
                    px(img, x, y, PAL["pink"][3] if (3 <= x <= 5 and y <= 4) else PAL["pink"][2])
                elif is_stitch:
                    px(img, x, y, PAL["rooftile"][0])
                elif y <= 8:
                    px(img, x, y, PAL["pink"][2] if x <= 4 else PAL["pink"][1])
                elif y <= 10:
                    px(img, x, y, PAL["pink"][1] if x <= 4 else PAL["rooftile"][1])
                else:
                    px(img, x, y, PAL["pink"][0])
            elif x >= 19:
                # Right raised cushion end front lobe: plump lit crest (y = yt..yt+1) & quilted front
                if y == yt:
                    px(img, x, y, PAL["pink"][3] if x <= 21 else PAL["pink"][2])
                elif is_stitch:
                    px(img, x, y, PAL["rooftile"][0])
                elif y <= 9:
                    px(img, x, y, PAL["pink"][2] if x <= 21 else PAL["pink"][1])
                elif y <= 11:
                    px(img, x, y, PAL["rooftile"][1])
                else:
                    px(img, x, y, PAL["pink"][0])
            else:
                # Center quilted bolster cradle
                if y == yt:
                    # Cushioned upper roll lip catching top-left light
                    px(img, x, y, PAL["pink"][3] if x <= 12 else PAL["pink"][2])
                elif is_stitch:
                    px(img, x, y, PAL["rooftile"][0] if y < 12 else PAL["pink"][0])
                elif y == yt + 1:
                    # Puffy top-left quilted diamond highlights
                    px(img, x, y, PAL["pink"][2] if (x + y) % 4 == 2 else PAL["pink"][1])
                elif y == 11:
                    px(img, x, y, PAL["pink"][1] if x < 14 else PAL["rooftile"][1])
                elif y == 12:
                    px(img, x, y, PAL["rooftile"][1])
                else:
                    px(img, x, y, PAL["pink"][0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-blackberry-dye-skein", (32, 16), draw_blackberry_dye_skein()),
        ("fa-honeycomb-wax-pail", (32, 32), draw_honeycomb_wax_pail()),
        ("fa-potion-bottle-bolster", (32, 16), draw_potion_bottle_bolster()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()