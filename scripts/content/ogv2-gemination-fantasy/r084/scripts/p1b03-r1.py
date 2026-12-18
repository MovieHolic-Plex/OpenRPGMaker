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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


RAMP: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMP.values() for c in cols
}


def put(img: Image.Image, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_line_px(
    img: Image.Image,
    w: int,
    h: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put(img, w, h, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def is_outline_cell(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )


def draw_camel_bell_footbath() -> Image.Image:
    """32x32: Oversized brass camel bell mouth-up on a woven ring, wide oval water, red tassel on side loop."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    brass = RAMP["yellow"]
    water = RAMP["glass"]
    straw = RAMP["straw"]
    red = RAMP["red"]
    shad = RAMP["pavement"]

    cx = 13.5

    # 1. Soft opaque contact shadow under the woven ring and hanging tassel
    for y in range(25, 31):
        for x in range(3, 30):
            d_ring = ((x - cx) / 10.6) ** 2 + ((y - 27.6) / 2.5) ** 2
            d_tas = ((x - 26.8) / 2.3) ** 2 + ((y - 28.2) / 1.2) ** 2
            if d_ring <= 0.72 or d_tas <= 0.6:
                put(img, w, h, x, y, shad[0])
            elif d_ring <= 1.0 or d_tas <= 1.0:
                put(img, w, h, x, y, shad[1])

    # 2. Back shoulders of the woven straw ring peeking behind bell base
    back_ring_mask: set[tuple[int, int]] = set()
    for y in range(19, 26):
        for x in range(3, 25):
            d_out = ((x - cx) / 10.2) ** 2 + ((y - 24.0) / 4.0) ** 2
            d_in = ((x - cx) / 6.8) ** 2 + ((y - 24.0) / 2.2) ** 2
            if d_out <= 1.0 and d_in >= 0.85 and y <= 24:
                back_ring_mask.add((x, y))

    for x, y in back_ring_mask:
        if is_outline_cell(back_ring_mask, x, y):
            put(img, w, h, x, y, straw[0])
        else:
            twist = (x + y) % 3 == 0
            if x < cx:
                put(img, w, h, x, y, straw[2] if twist else straw[4])
            else:
                put(img, w, h, x, y, straw[1] if twist else straw[2])

    # 3. Upturned oversized brass camel bell (mouth-up 3/4 view)
    def bell_hw(yf: float) -> float:
        if yf < 7.5:
            return 12.0
        if yf <= 9.4:
            return 12.0
        if yf <= 10.6:
            return 10.8
        if yf <= 17.0:
            return 10.8 - 0.14 * (yf - 10.6)
        t = (yf - 17.0) / 8.8
        if t >= 1.0:
            return 0.0
        return 9.9 * math.sqrt(max(0.0, 1.0 - t * t))

    def in_top_ellipse(x: int, y: int) -> bool:
        return ((x - cx) / 12.0) ** 2 + ((y - 8.0) / 5.0) ** 2 <= 1.0

    def in_rolled_lip(x: int, y: int) -> bool:
        return ((x - cx) / 12.0) ** 2 + ((y - 9.3) / 5.0) ** 2 <= 1.0

    bell_mask: set[tuple[int, int]] = set()
    for y in range(2, 27):
        for x in range(1, 27):
            if in_top_ellipse(x, y) or in_rolled_lip(x, y):
                bell_mask.add((x, y))
            elif 8 <= y <= 25:
                hw = bell_hw(float(y))
                if hw > 0.5 and abs(x - cx) <= hw:
                    bell_mask.add((x, y))

    # Paint bell exterior body and flared rim front lip
    for x, y in bell_mask:
        if in_top_ellipse(x, y):
            continue
        if is_outline_cell(bell_mask, x, y):
            put(img, w, h, x, y, brass[0])
            continue

        if in_rolled_lip(x, y):
            u = (x - cx) / 12.0
            if not in_rolled_lip(x, y + 1):
                put(img, w, h, x, y, brass[1] if u < 0.2 else brass[0])
            elif -0.65 <= u <= -0.15:
                put(img, w, h, x, y, brass[5])
            elif u < 0.25:
                put(img, w, h, x, y, brass[4])
            elif u < 0.62:
                put(img, w, h, x, y, brass[3])
            else:
                put(img, w, h, x, y, brass[2])
        else:
            hw = max(1.0, bell_hw(float(y)))
            u = (x - cx) / hw
            if in_rolled_lip(x, y - 1):
                put(img, w, h, x, y, brass[1] if u < 0.35 else brass[0])
                continue

            if u < -0.76:
                col = brass[2]
            elif u < -0.56:
                col = brass[4]
            elif u < -0.36:
                col = brass[5] if y <= 20 else brass[4]
            elif u < 0.14:
                col = brass[3]
            elif u < 0.58:
                col = brass[2]
            else:
                col = brass[1]

            # Engraved camel-bell decorative band and studs following 3/4 ellipse
            band_rad = max(0.0, 1.0 - ((x - cx) / 10.5) ** 2)
            y_band = 15.6 + 3.1 * math.sqrt(band_rad)
            yb = int(round(y_band))
            if y == yb:
                if int(round(x)) % 3 == 0 and abs(u) < 0.78:
                    col = brass[5] if u < 0.15 else brass[3]
                else:
                    col = brass[1] if u < 0.45 else brass[0]
            elif y == yb + 1 and abs(u) < 0.82:
                col = brass[5] if -0.65 <= u <= -0.15 else (brass[4] if u < 0.25 else brass[2])

            put(img, w, h, x, y, col)

    # Paint top mouth plane and wide oval water surface
    top_mask = {(x, y) for (x, y) in bell_mask if in_top_ellipse(x, y)}
    for x, y in top_mask:
        if is_outline_cell(bell_mask, x, y):
            put(img, w, h, x, y, brass[0])
            continue

        d_mouth = ((x - cx) / 9.8) ** 2 + ((y - 8.1) / 3.6) ** 2
        d_water = ((x - cx) / 9.3) ** 2 + ((y - 8.4) / 3.25) ** 2

        if d_mouth > 1.0:
            if x < cx + 1 and y <= 8:
                col = brass[5] if (x < cx - 2 and y <= 7) else brass[4]
            elif x < cx - 1 and y > 8:
                col = brass[5] if y >= 10 else brass[4]
            elif x < cx + 5:
                col = brass[3]
            else:
                col = brass[2]
            if y >= 11 and not in_top_ellipse(x, y + 1):
                col = brass[4] if x < cx else brass[2]
            put(img, w, h, x, y, col)
        elif d_water > 1.0:
            if y <= 7 and x < cx + 2:
                put(img, w, h, x, y, brass[1])
            elif x >= cx + 2 and y <= 8:
                put(img, w, h, x, y, brass[3])
            else:
                put(img, w, h, x, y, brass[0] if y >= 11 else brass[2])
        else:
            if y <= 6 or (x <= 9 and y <= 7):
                col = water[2] if (y == 5 or x <= 7) else water[3]
            elif d_water > 0.78:
                col = water[3] if x < cx else water[4]
            elif x >= cx - 1 and y >= 8:
                col = water[5]
            else:
                col = water[4]
            put(img, w, h, x, y, col)

    # Crisp oval water ripple and specular sparkles inside water surface
    ripple_pts_mid = [
        (10, 8), (11, 7), (12, 7), (15, 7), (16, 7), (18, 8),
        (11, 9), (12, 10), (15, 10), (17, 9),
    ]
    for rx, ry in ripple_pts_mid:
        put(img, w, h, rx, ry, water[5])
    sparkle_pts = [(9, 8), (10, 7), (13, 7), (14, 7), (15, 9), (16, 9), (19, 8)]
    for sx, sy in sparkle_pts:
        put(img, w, h, sx, sy, water[6])

    # 4. Front arc of the woven straw ring cradling the bell crown
    front_ring_mask: set[tuple[int, int]] = set()
    for x in range(4, 24):
        rad = max(0.0, 1.0 - ((x - cx) / 9.8) ** 2)
        yc = 23.1 + 3.2 * math.sqrt(rad)
        for y in range(21, 29):
            if abs(y - yc) <= 2.05:
                front_ring_mask.add((x, y))

    for x, y in front_ring_mask:
        rad = max(0.0, 1.0 - ((x - cx) / 9.8) ** 2)
        yc = 23.1 + 3.2 * math.sqrt(rad)
        if is_outline_cell(front_ring_mask, x, y):
            put(img, w, h, x, y, straw[0])
        else:
            strand = (x + y) % 3
            upper = y < yc
            if x < cx - 1:
                if strand == 0:
                    col = straw[2]
                elif upper:
                    col = straw[5] if x < 10 else straw[4]
                else:
                    col = straw[3]
            elif x < cx + 4:
                if strand == 0:
                    col = straw[1]
                elif upper:
                    col = straw[4]
                else:
                    col = straw[2]
            else:
                if strand == 0:
                    col = straw[1]
                else:
                    col = straw[3] if upper else straw[2]
            put(img, w, h, x, y, col)

    # 5. Side brass loop and knotted red silk tassel on right side
    loop_pixels = {
        (24, 12): brass[0], (25, 12): brass[0], (26, 12): brass[0], (27, 12): brass[0],
        (24, 13): brass[3], (25, 13): brass[5], (26, 13): brass[4], (27, 13): brass[3], (28, 13): brass[0],
        (24, 14): brass[1], (27, 14): brass[3], (28, 14): brass[0],
        (24, 15): brass[0], (27, 15): brass[2], (28, 15): brass[0],
        (25, 16): brass[0], (26, 16): brass[2], (27, 16): brass[0],
    }
    put(img, w, h, 25, 14, (0, 0, 0, 0))
    put(img, w, h, 26, 14, (0, 0, 0, 0))
    for (lx, ly), col in loop_pixels.items():
        put(img, w, h, lx, ly, col)

    knot_pixels = {
        (25, 15): red[0], (26, 15): red[4], (27, 15): red[0],
        (25, 16): red[0], (26, 16): red[5], (27, 16): red[3], (28, 16): red[0],
        (25, 17): red[0], (26, 17): red[3], (27, 17): red[2], (28, 17): red[0],
    }
    for (kx, ky), col in knot_pixels.items():
        put(img, w, h, kx, ky, col)

    put(img, w, h, 25, 18, brass[0])
    put(img, w, h, 26, 18, brass[5])
    put(img, w, h, 27, 18, brass[3])
    put(img, w, h, 28, 18, brass[0])

    tassel_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        19: [(25, red[0]), (26, red[4]), (27, red[3]), (28, red[1]), (29, red[0])],
        20: [(24, red[0]), (25, red[4]), (26, red[5]), (27, red[2]), (28, red[3]), (29, red[0])],
        21: [(24, red[0]), (25, red[5]), (26, red[4]), (27, red[1]), (28, red[3]), (29, red[1]), (30, red[0])],
        22: [(24, red[0]), (25, red[4]), (26, red[3]), (27, red[1]), (28, red[3]), (29, red[2]), (30, red[0])],
        23: [(24, red[0]), (25, red[4]), (26, red[3]), (27, red[1]), (28, red[3]), (29, red[1]), (30, red[0])],
        24: [(24, red[0]), (25, red[3]), (26, red[2]), (27, red[0]), (28, red[2]), (29, red[1]), (30, red[0])],
        25: [(24, red[0]), (25, red[3]), (26, red[0]), (27, red[2]), (28, red[0]), (29, red[2]), (30, red[0])],
        26: [(25, red[0]), (27, red[0]), (29, red[0])],
    }
    for ty, entries in tassel_rows.items():
        for tx, col in entries:
            put(img, w, h, tx, ty, col)

    return img


def draw_dune_saffron_parasol() -> Image.Image:
    """48x48: Low parasol with 6 pointed violet cloth petals, saffron-orange hub, crooked pole, broad sandstone foot."""
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    violet = [
        RAMP["ink"][0],
        RAMP["ink"][1],
        RAMP["ink"][2],
        RAMP["concrete"][1],
        RAMP["white"][0],
        RAMP["white"][1],
    ]
    saffron = RAMP["orange"]
    wood = RAMP["wood"]
    sand = RAMP["cream"]
    shad = RAMP["pavement"]
    under = RAMP["darkwood"]

    # 1. Soft opaque contact shadow under the broad sandstone foot
    for y in range(39, 47):
        for x in range(7, 41):
            d = ((x - 23.5) / 15.8) ** 2 + ((y - 42.8) / 3.4) ** 2
            if d <= 0.76:
                put(img, w, h, x, y, shad[0])
            elif d <= 1.0:
                put(img, w, h, x, y, shad[1])

    # 2. Broad sandstone foot in 3/4 view
    def top_sand_d(x: float, y: float) -> float:
        return ((x - 23.5) / 12.4) ** 2 + ((y - 36.2) / 3.3) ** 2

    def bot_sand_d(x: float, y: float) -> float:
        return ((x - 23.5) / 14.6) ** 2 + ((y - 41.2) / 3.7) ** 2

    foot_mask: set[tuple[int, int]] = set()
    for y in range(32, 46):
        for x in range(8, 40):
            if top_sand_d(x, y) <= 1.0 or bot_sand_d(x, y) <= 1.0:
                foot_mask.add((x, y))
            elif 36 <= y <= 42:
                t = max(0.0, min(1.0, (y - 36.2) / 5.0))
                rx = 12.4 + (14.6 - 12.4) * t
                cy_s = 36.2 + (41.2 - 36.2) * t
                ry = 3.3 + (3.7 - 3.3) * t
                if ((x - 23.5) / rx) ** 2 + ((y - cy_s) / ry) ** 2 <= 1.0:
                    foot_mask.add((x, y))

    for x, y in foot_mask:
        if is_outline_cell(foot_mask, x, y):
            put(img, w, h, x, y, sand[0])
            continue

        td = top_sand_d(x, y)
        if td <= 1.0:
            if not (top_sand_d(x, y + 1) <= 1.0) and y >= 36:
                if x < 21:
                    col = sand[6]
                elif x < 29:
                    col = sand[5]
                else:
                    col = sand[4]
            else:
                if 24 <= x <= 33 and 35 <= y <= 38 and (y - 35) <= (x - 23) * 0.5 + 1.2:
                    col = sand[2] if x < 30 else sand[3]
                elif x < 18:
                    col = sand[5]
                elif x < 27:
                    col = sand[4]
                else:
                    col = sand[3]
            put(img, w, h, x, y, col)
        else:
            u = (x - 23.5) / 14.6
            if u < -0.52:
                col = sand[4]
            elif u < -0.05:
                col = sand[3]
            elif u < 0.45:
                col = sand[2]
            else:
                col = sand[1]

            y_groove = int(round(39.4 + 2.6 * math.sqrt(max(0.0, 1.0 - u * u))))
            if y == y_groove:
                col = sand[1] if u >= -0.1 else sand[2]
            elif y == y_groove + 1 and u < 0.35:
                col = sand[4] if u < -0.15 else sand[3]

            if (x, y) in {(15, 40), (15, 41), (26, 41), (26, 42), (32, 39), (32, 40)}:
                col = sand[1]
            put(img, w, h, x, y, col)

    # Raised sandstone socket collar around pole base
    for y in range(34, 39):
        for x in range(19, 30):
            ds = ((x - 24.0) / 4.4) ** 2 + ((y - 36.2) / 1.9) ** 2
            if ds <= 1.0:
                if ds > 0.65:
                    if y >= 37:
                        put(img, w, h, x, y, sand[1] if x >= 24 else sand[2])
                    else:
                        put(img, w, h, x, y, sand[5] if x < 24 else sand[3])
                else:
                    put(img, w, h, x, y, sand[5] if x < 24 else sand[3])

    # 3. Recessed canopy underside shadow behind upper pole
    for y in range(17, 21):
        for x in range(17, 30):
            if ((x - 23.5) / 6.5) ** 2 + ((y - 18.5) / 2.2) ** 2 <= 1.0:
                put(img, w, h, x, y, under[1] if y == 19 else violet[0])

    # 4. Crooked wooden pole planted into the sandstone socket
    pole_centers: dict[int, float] = {
        18: 23.2,
        19: 22.9,
        20: 22.4,
        21: 21.8,
        22: 21.1,
        23: 20.4,
        24: 19.8,
        25: 19.3,
        26: 19.1,
        27: 19.3,
        28: 19.8,
        29: 20.5,
        30: 21.3,
        31: 22.0,
        32: 22.7,
        33: 23.2,
        34: 23.6,
        35: 23.9,
        36: 24.0,
    }
    for y, pxf in pole_centers.items():
        xc = int(round(pxf))
        in_canopy_shadow = y <= 21
        upper_bend = 22 <= y <= 27
        for dx in range(-2, 3):
            px_x = xc + dx
            if dx == -2 or dx == 2:
                col = wood[0]
            elif in_canopy_shadow:
                col = wood[2] if dx == -1 else wood[1]
            elif dx == -1:
                col = wood[6] if upper_bend else wood[5]
            elif dx == 0:
                col = wood[4] if upper_bend else wood[3]
            else:
                col = wood[2] if (y % 4 != 0) else wood[1]
            put(img, w, h, px_x, y, col)

    put(img, w, h, 16, 25, wood[0])
    put(img, w, h, 16, 26, wood[0])
    put(img, w, h, 17, 25, wood[5])
    put(img, w, h, 17, 26, wood[3])
    put(img, w, h, 16, 27, wood[0])
    for sx in range(22, 27):
        put(img, w, h, sx, 37, wood[0])

    # 5. Low parasol canopy: 6 pointed violet cloth petals spreading from saffron-orange hub
    rim_cx, rim_cy = 23.5, 12.5
    hub_cx, hub_cy = 23.5, 10.2
    rx_tip, ry_tip = 21.3, 10.6

    canopy_mask: set[tuple[int, int]] = set()
    pixel_petal_info: dict[tuple[int, int], tuple[int, float, float, float]] = {}

    for y in range(2, 25):
        for x in range(1, 47):
            nx = (x - rim_cx) / rx_tip
            ny = (y - rim_cy) / ry_tip
            r = math.hypot(nx, ny)
            theta = math.atan2(ny, nx)
            sector_f = (theta % (2.0 * math.pi)) / (math.pi / 3.0)
            p_idx = int(math.floor(sector_f + 0.5)) % 6
            rib_off = ((theta - p_idx * (math.pi / 3.0) + math.pi) % (2.0 * math.pi)) - math.pi
            phase = min(1.0, abs(rib_off) / (math.pi / 6.0))
            r_max = 0.62 + 0.38 * ((1.0 - phase) ** 1.65)
            if r <= r_max:
                canopy_mask.add((x, y))
                pixel_petal_info[(x, y)] = (p_idx, rib_off, phase, r / max(0.01, r_max))

    light_angle = -2.356
    for x, y in canopy_mask:
        if is_outline_cell(canopy_mask, x, y):
            put(img, w, h, x, y, violet[0])
            continue

        p_idx, rib_off, _phase, r_norm = pixel_petal_info[(x, y)]
        th_hub = math.atan2((y - hub_cy) / 0.55, x - hub_cx)
        base_light = math.cos(th_hub - light_angle)

        facet_tilt = -0.24 if rib_off < 0 else 0.24
        if p_idx in (2, 3, 4):
            facet_tilt = 0.22 if rib_off < 0 else -0.18

        dome_boost = 0.20 * (1.0 - r_norm)
        lv = base_light + facet_tilt + dome_boost

        if lv > 0.78:
            col = violet[5]
        elif lv > 0.35:
            col = violet[4]
        elif lv > -0.08:
            col = violet[3]
        elif lv > -0.52:
            col = violet[2]
        else:
            col = violet[1]

        put(img, w, h, x, y, col)

    hx_i, hy_i = int(round(hub_cx)), int(round(hub_cy))
    for k in range(6):
        ang_v = k * (math.pi / 3.0) + (math.pi / 6.0)
        vx = int(round(rim_cx + rx_tip * 0.60 * math.cos(ang_v)))
        vy = int(round(rim_cy + ry_tip * 0.60 * math.sin(ang_v)))
        seam_col = violet[2] if k in (2, 3, 4) else violet[1]
        draw_line_px(img, w, h, hx_i, hy_i, vx, vy, seam_col)

        ang_t = k * (math.pi / 3.0)
        tx = int(round(rim_cx + rx_tip * 0.88 * math.cos(ang_t)))
        ty = int(round(rim_cy + ry_tip * 0.88 * math.sin(ang_t)))
        rib_col = violet[5] if k in (2, 3, 4) else (violet[4] if k in (1, 5) else violet[3])
        draw_line_px(img, w, h, hx_i, hy_i, tx, ty, rib_col)

        if (tx, ty) in canopy_mask and not is_outline_cell(canopy_mask, tx, ty):
            put(img, w, h, tx, ty, saffron[4] if k in (2, 3, 4) else saffron[3])

    for x, y in canopy_mask:
        if is_outline_cell(canopy_mask, x, y):
            put(img, w, h, x, y, violet[0])

    # 6. Saffron-orange hub at top center of the canopy
    hub_mask: set[tuple[int, int]] = set()
    for y in range(6, 16):
        for x in range(16, 32):
            nx = (x - hub_cx) / 6.4
            ny = (y - hub_cy) / 3.6
            r = math.hypot(nx, ny)
            theta = math.atan2(ny, nx)
            sec = (theta % (2.0 * math.pi)) / (math.pi / 3.0)
            p_i = int(math.floor(sec + 0.5)) % 6
            roff = ((theta - p_i * (math.pi / 3.0) + math.pi) % (2.0 * math.pi)) - math.pi
            ph = min(1.0, abs(roff) / (math.pi / 6.0))
            rm = 0.72 + 0.28 * ((1.0 - ph) ** 1.4)
            if r <= rm:
                hub_mask.add((x, y))

    for x, y in hub_mask:
        if is_outline_cell(hub_mask, x, y):
            put(img, w, h, x, y, saffron[0])
        else:
            dx = x - hub_cx
            dy = y - hub_cy
            if dx < -1.2 and dy <= 0.5:
                col = saffron[5]
            elif dx + dy * 1.4 < 0.8:
                col = saffron[4]
            elif dx + dy * 1.4 < 3.2:
                col = saffron[3]
            else:
                col = saffron[2]
            put(img, w, h, x, y, col)

    finial = {
        (23, 7): saffron[0], (24, 7): saffron[0],
        (22, 8): saffron[0], (23, 8): saffron[5], (24, 8): saffron[4], (25, 8): saffron[0],
        (22, 9): saffron[0], (23, 9): saffron[4], (24, 9): saffron[3], (25, 9): saffron[0],
        (23, 10): saffron[1], (24, 10): saffron[1],
    }
    for (fx, fy), col in finial.items():
        put(img, w, h, fx, fy, col)

    return img


def draw_potters_camel_stamp_seat() -> Image.Image:
    """32x32: Single red clay block forming a low saddle seat between two rounded humps, turquoise glaze dip line."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    clay = RAMP["brick"]
    glaze = RAMP["teal"]
    shad = RAMP["pavement"]

    y_back: dict[int, int] = {
        2: 11,
        3: 8,
        4: 6,
        5: 5,
        6: 4, 7: 4, 8: 4,
        9: 5,
        10: 6,
        11: 7,
        12: 8,
        13: 9,
        14: 10, 15: 10, 16: 10, 17: 10,
        18: 9,
        19: 8,
        20: 7,
        21: 6,
        22: 5,
        23: 4, 24: 4, 25: 4,
        26: 5,
        27: 6,
        28: 8,
        29: 11,
    }

    y_front_rim: dict[int, int] = {
        3: 14,
        4: 13,
        5: 12,
        6: 12, 7: 12, 8: 12,
        9: 13,
        10: 14,
        11: 15,
        12: 16,
        13: 17,
        14: 18, 15: 18, 16: 18, 17: 18,
        18: 17,
        19: 16,
        20: 15,
        21: 14,
        22: 13,
        23: 12, 24: 12, 25: 12,
        26: 12,
        27: 13,
        28: 14,
    }

    y_bot: dict[int, int] = {
        2: 24,
        3: 26,
        4: 27,
        **{x: 28 for x in range(5, 27)},
        27: 27,
        28: 26,
        29: 24,
    }

    # 1. Soft opaque contact shadow underneath and slightly down-right of the clay block
    for x in range(3, 31):
        yb = y_bot.get(x, 25)
        if 3 <= x <= 29:
            put(img, w, h, x, yb + 1, shad[0] if 5 <= x <= 27 else shad[1])
        if 6 <= x <= 26:
            put(img, w, h, x, yb + 2, shad[1])
    for sy in range(25, 29):
        put(img, w, h, 29, sy, shad[0])
        put(img, w, h, 30, sy, shad[1])

    # 2. Build full clay block mask and paint 3/4 top surface and front vertical clay face
    clay_mask: set[tuple[int, int]] = set()
    for x in range(2, 30):
        for y in range(y_back[x], y_bot[x] + 1):
            clay_mask.add((x, y))

    for x, y in clay_mask:
        if is_outline_cell(clay_mask, x, y):
            put(img, w, h, x, y, clay[0])
            continue

        yfr = y_front_rim.get(x, 14)

        if y < yfr:
            yb_l = y_back.get(x - 1, y_back[x])
            yb_r = y_back.get(x + 1, y_back[x])
            slope = yb_r - yb_l

            if slope < 0:
                col = clay[6] if (y <= y_back[x] + 3 and x in (5, 6, 20, 21, 22)) else clay[5]
            elif slope == 0:
                if x <= 8:
                    col = clay[6] if y <= 6 else clay[5]
                elif x <= 18:
                    col = clay[4] if x >= 15 else clay[5]
                else:
                    col = clay[4]
            else:
                if x <= 14:
                    col = clay[4] if x <= 11 else clay[3]
                else:
                    col = clay[3] if x <= 26 else clay[2]
            put(img, w, h, x, y, col)

        elif y == yfr:
            if 4 <= x <= 8 or 19 <= x <= 23:
                col = clay[6]
            elif 9 <= x <= 18:
                col = clay[5]
            elif x <= 25:
                col = clay[4]
            else:
                col = clay[3]
            put(img, w, h, x, y, col)

        else:
            if x <= 10:
                if x <= 4:
                    col = clay[3]
                elif x <= 7:
                    col = clay[4] if y <= 21 else clay[3]
                else:
                    col = clay[3] if y <= 22 else clay[2]
            elif x <= 19:
                if y == yfr + 1:
                    col = clay[2]
                elif x <= 15:
                    col = clay[3] if y <= 25 else clay[2]
                else:
                    col = clay[2] if y <= 25 else clay[1]
            else:
                if x <= 22:
                    col = clay[4] if y <= 19 else clay[3]
                elif x <= 25:
                    col = clay[2]
                else:
                    col = clay[1]

            if y == y_bot[x] - 1:
                col = clay[1] if x >= 15 else clay[2]

            put(img, w, h, x, y, col)

    # 3. Potter's impressed clay stamps on the front face
    for sx in range(13, 19):
        put(img, w, h, sx, 21, clay[1])
        put(img, w, h, sx, 25, clay[4] if sx <= 16 else clay[3])
    for sy in range(22, 25):
        put(img, w, h, 13, sy, clay[1])
        put(img, w, h, 18, sy, clay[1])
    for sx in range(14, 18):
        for sy in range(22, 25):
            put(img, w, h, sx, sy, clay[2])
    put(img, w, h, 14, 23, clay[4])
    put(img, w, h, 15, 24, clay[3])
    put(img, w, h, 16, 23, clay[4])
    put(img, w, h, 17, 24, clay[3])

    left_stamp = {
        (6, 16): clay[1], (7, 16): clay[1],
        (5, 17): clay[1], (6, 17): clay[2], (7, 17): clay[5],
        (6, 18): clay[5], (7, 18): clay[5],
    }
    right_stamp = {
        (23, 16): clay[1], (24, 16): clay[1],
        (22, 17): clay[1], (23, 17): clay[1], (24, 17): clay[3],
        (23, 18): clay[3], (24, 18): clay[3],
    }
    for (sx, sy), col in left_stamp.items():
        put(img, w, h, sx, sy, col)
    for (sx, sy), col in right_stamp.items():
        put(img, w, h, sx, sy, col)

    # 4. Glossy turquoise glaze line following the dip across the 3/4 top surface
    for x in range(5, 27):
        yg = (y_back[x] + y_front_rim[x]) // 2
        yb_l = y_back.get(x - 1, y_back[x])
        yb_r = y_back.get(x + 1, y_back[x])
        slope = yb_r - yb_l

        if x in (5, 26):
            put(img, w, h, x, yg, glaze[1] if x == 26 else glaze[2])
            if x == 5:
                put(img, w, h, x, yg + 1, glaze[3])
            else:
                put(img, w, h, x, yg + 1, glaze[1])
            continue

        top_edge = glaze[0] if x >= 24 else glaze[1]
        bot_edge = glaze[1] if x >= 23 else glaze[2]

        if slope < 0 or x in (6, 7):
            core = glaze[5] if x in (6, 7, 19, 20, 21) else glaze[4]
            bot_edge = glaze[3] if x in (6, 7, 20, 21) else glaze[2]
        elif slope == 0:
            if x <= 8:
                core = glaze[4]
            elif x <= 17:
                core = glaze[4] if x in (15, 16) else glaze[3]
            else:
                core = glaze[3]
        else:
            core = glaze[3] if x <= 13 else glaze[2]

        put(img, w, h, x, yg - 1, top_edge)
        put(img, w, h, x, yg, core)
        put(img, w, h, x, yg + 1, bot_edge)

    put(img, w, h, 15, 16, glaze[3])
    put(img, w, h, 16, 16, glaze[2])
    put(img, w, h, 15, 17, glaze[4])
    put(img, w, h, 16, 17, glaze[1])
    put(img, w, h, 15, 18, glaze[5])
    put(img, w, h, 16, 18, glaze[2])
    put(img, w, h, 15, 19, glaze[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-camel-bell-footbath", (32, 32), draw_camel_bell_footbath()),
        ("fa-dune-saffron-parasol", (48, 48), draw_dune_saffron_parasol()),
        ("fa-potters-camel-stamp-seat", (32, 32), draw_potters_camel_stamp_seat()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()