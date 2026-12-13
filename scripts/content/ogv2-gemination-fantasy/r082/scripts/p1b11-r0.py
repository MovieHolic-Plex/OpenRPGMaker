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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-market-pineapple-leaf-brooms (32x48)
# ---------------------------------------------------------------------------
def draw_broom_handle(
    img: Image.Image,
    x_top: float,
    x_bot: float,
    y_top: int,
    y_bot: int,
    width: int,
    shade_bias: int = 0,
) -> None:
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]

    # 3/4 oval cut endgrain top cap
    xt = int(round(x_top))
    if width == 4:
        hline(img, xt + 1, xt + 2, y_top, wood[0])
        put(img, xt, y_top + 1, wood[0])
        put(img, xt + 1, y_top + 1, cedar[min(6, 6 - shade_bias)])
        put(img, xt + 2, y_top + 1, cedar[max(3, 5 - shade_bias)])
        put(img, xt + 3, y_top + 1, wood[0])
        put(img, xt, y_top + 2, wood[0])
        put(img, xt + 1, y_top + 2, wood[max(3, 5 - shade_bias)])
        put(img, xt + 2, y_top + 2, wood[max(2, 4 - shade_bias)])
        put(img, xt + 3, y_top + 2, wood[0])
        shaft_start = y_top + 3
    else:  # width == 5 (front hero handle)
        hline(img, xt + 1, xt + 3, y_top, wood[0])
        put(img, xt, y_top + 1, wood[0])
        put(img, xt + 1, y_top + 1, cedar[6])
        put(img, xt + 2, y_top + 1, cedar[5])
        put(img, xt + 3, y_top + 1, cedar[4])
        put(img, xt + 4, y_top + 1, wood[0])
        put(img, xt, y_top + 2, wood[0])
        put(img, xt + 1, y_top + 2, wood[6])
        put(img, xt + 2, y_top + 2, wood[5])
        put(img, xt + 3, y_top + 2, wood[3])
        put(img, xt + 4, y_top + 2, wood[0])
        shaft_start = y_top + 3

    span = max(1, y_bot - y_top)
    for y in range(shaft_start, y_bot + 1):
        t = (y - y_top) / span
        x0 = int(round(x_top + (x_bot - x_top) * t))
        if width == 4:
            put(img, x0, y, wood[0])
            s1 = max(2, 5 - shade_bias - (1 if y % 5 == 0 else 0))
            s2 = max(1, 3 - shade_bias + (1 if y % 7 == 2 else 0))
            put(img, x0 + 1, y, wood[s1])
            put(img, x0 + 2, y, wood[s2])
            put(img, x0 + 3, y, wood[0])
        else:
            put(img, x0, y, wood[0])
            put(img, x0 + 1, y, wood[6 if y < y_top + 9 else 5])
            put(img, x0 + 2, y, wood[4 if y % 4 != 0 else 5])
            put(img, x0 + 3, y, wood[2 if y % 6 != 0 else 3])
            put(img, x0 + 4, y, wood[0])


def draw_straw_binding(
    img: Image.Image,
    y_top: int,
    y_bot: int,
    top_x0: float,
    top_x1: float,
    bot_x0: float,
    bot_x1: float,
    shade_bias: int = 0,
    front_dip: bool = False,
) -> None:
    straw = RAMP["straw"]
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        x0 = int(round(top_x0 + (bot_x0 - top_x0) * t))
        x1 = int(round(top_x1 + (bot_x1 - top_x1) * t))
        w = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / w
            dip = 1 if (front_dip and 0.25 <= u <= 0.75) else 0
            if x == x0 or x == x1:
                put(img, x, y, straw[0])
            elif y == y_top:
                put(img, x, y, straw[0])
            elif y == y_top + 1:
                # 3/4 top collar shoulder plane of the wide straw cuff
                idx = 5 if u < 0.45 else (4 if u < 0.75 else 3)
                put(img, x, y, straw[max(1, idx - shade_bias)])
            elif y == y_bot:
                put(img, x, y, straw[0])
            else:
                band = (y - y_top - dip) % 2
                plait = (x + (y - dip)) % 3 == 0
                if u < 0.32:
                    base = 5 if band == 0 else 4
                elif u < 0.65:
                    base = 4 if band == 0 else 3
                else:
                    base = 2 if band == 0 else 1
                if plait and base > 1:
                    base -= 1
                put(img, x, y, straw[max(1, min(5, base - shade_bias))])


def draw_leaf_bristles(
    img: Image.Image,
    y_top: int,
    y_bot: int,
    top_x0: float,
    top_x1: float,
    bot_x0: float,
    bot_x1: float,
    num_blades: int,
    tip_offsets: list[int],
    shade_bias: int = 0,
) -> None:
    fol = RAMP["foliage"]
    w_img, h_img = img.size
    mask = [[False] * w_img for _ in range(h_img)]
    blade_map = [[(0, 0.0, 0.0, 0.0)] * w_img for _ in range(h_img)]

    span = max(1, y_bot - y_top)
    for y in range(y_top, min(h_img, y_bot + 4)):
        t = max(0.0, (y - y_top) / span)
        flare = t ** 0.85
        xl = int(round(top_x0 + (bot_x0 - top_x0) * flare))
        xr = int(round(top_x1 + (bot_x1 - top_x1) * flare))
        if xr <= xl:
            continue
        for x in range(max(0, xl), min(w_img, xr + 1)):
            u = (x - xl) / max(1, xr - xl)
            bpos = min(num_blades - 0.001, max(0.0, u * num_blades))
            bidx = int(bpos)
            bfrac = bpos - bidx
            # Stiff pointed pineapple-leaf blade apex
            cleft_cut = 1 if (bfrac < 0.16 or bfrac > 0.84) else 0
            local_max_y = y_bot + tip_offsets[bidx % len(tip_offsets)] - cleft_cut
            if y <= local_max_y:
                mask[y][x] = True
                blade_map[y][x] = (bidx, bfrac, u, t)

    for y in range(h_img):
        for x in range(w_img):
            if not mask[y][x]:
                continue
            is_outline = (
                x == 0
                or x == w_img - 1
                or y == 0
                or y == h_img - 1
                or not (mask[y - 1][x] and mask[y + 1][x] and mask[y][x - 1] and mask[y][x + 1])
            )
            if is_outline:
                put(img, x, y, fol[0])
                continue

            bidx, bfrac, u, t = blade_map[y][x]
            # Deep fibrous split between stiff blades toward the bottom
            if t > 0.58 and (bfrac > 0.80 or bfrac < 0.10):
                put(img, x, y, fol[0 if t > 0.80 else 1])
                continue

            # 3/4 top-left sunlit leaf shoulder + individual sword-blade ridges
            if t < 0.28:
                shade = 6 if (u < 0.42 and bfrac < 0.55) else (5 if u < 0.72 else 3)
            elif t < 0.65:
                if bfrac < 0.38:
                    shade = 5 if u < 0.55 else 4
                elif bfrac < 0.72:
                    shade = 4 if u < 0.65 else 3
                else:
                    shade = 2
            else:
                if bfrac < 0.42:
                    shade = 4 if u < 0.55 else 3
                elif bfrac < 0.75:
                    shade = 3 if u < 0.60 else 2
                else:
                    shade = 1

            shade = max(1, min(6, shade - shade_bias))
            put(img, x, y, fol[shade])


def make_pineapple_leaf_brooms() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    asphalt = RAMP["asphalt"]
    straw = RAMP["straw"]

    # Soft multi-lobed contact shadow under the three splayed broom bases
    lobes = [(7.5, 43.0, 5.8, 2.1), (23.5, 43.5, 5.8, 2.1), (15.5, 44.6, 6.8, 2.2)]
    for y in range(40, 47):
        for x in range(2, 30):
            min_d = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in lobes)
            if min_d <= 0.62:
                put(img, x, y, asphalt[0])
            elif min_d <= 1.0:
                put(img, x, y, asphalt[1])

    # 1. Back-left splayed broom (handle top at y=5)
    draw_broom_handle(img, x_top=7.0, x_bot=8.0, y_top=5, y_bot=17, width=4, shade_bias=0)
    draw_leaf_bristles(
        img,
        y_top=23,
        y_bot=42,
        top_x0=5.0,
        top_x1=12.0,
        bot_x0=2.0,
        bot_x1=12.0,
        num_blades=5,
        tip_offsets=[-1, 1, 0, 1, 0],
        shade_bias=0,
    )
    draw_straw_binding(
        img, y_top=17, y_bot=24, top_x0=6.0, top_x1=12.0, bot_x0=5.0, bot_x1=12.0, shade_bias=0
    )

    # 2. Back-right splayed broom (staggered lower handle top at y=8)
    draw_broom_handle(img, x_top=21.0, x_bot=20.0, y_top=8, y_bot=19, width=4, shade_bias=1)
    draw_leaf_bristles(
        img,
        y_top=25,
        y_bot=43,
        top_x0=19.0,
        top_x1=26.0,
        bot_x0=19.0,
        bot_x1=29.0,
        num_blades=5,
        tip_offsets=[0, 1, 0, 1, -1],
        shade_bias=1,
    )
    draw_straw_binding(
        img, y_top=19, y_bot=26, top_x0=19.0, top_x1=25.0, bot_x0=19.0, bot_x1=26.0, shade_bias=1
    )

    # 3. Front-center broom (staggered tallest handle top at y=2)
    draw_broom_handle(img, x_top=13.0, x_bot=13.0, y_top=2, y_bot=18, width=5, shade_bias=0)
    draw_leaf_bristles(
        img,
        y_top=25,
        y_bot=44,
        top_x0=10.0,
        top_x1=20.0,
        bot_x0=8.0,
        bot_x1=22.0,
        num_blades=7,
        tip_offsets=[-1, 0, 1, 1, 1, 0, -1],
        shade_bias=0,
    )
    draw_straw_binding(
        img,
        y_top=18,
        y_bot=26,
        top_x0=12.0,
        top_x1=18.0,
        bot_x0=10.0,
        bot_x1=20.0,
        shade_bias=0,
        front_dip=True,
    )

    # Braided straw bundle tie cinching all three splayed brooms together + front knot
    for x in range(5, 27):
        bow = 1 if 10 <= x <= 20 else 0
        yb = 23 + bow
        if x == 5 or x == 26:
            put(img, x, yb, straw[0])
            put(img, x, yb + 1, straw[0])
        else:
            c_top = straw[5] if (x < 14 and x % 2 == 0) else (straw[4] if x < 19 else straw[2])
            c_bot = straw[3] if x < 16 else straw[1]
            put(img, x, yb, c_top)
            put(img, x, yb + 1, c_bot)

    # Central straw knot on front broom binding
    put(img, 14, 24, straw[0])
    put(img, 15, 24, straw[5])
    put(img, 16, 24, straw[4])
    put(img, 17, 24, straw[0])
    put(img, 14, 25, straw[0])
    put(img, 15, 25, straw[4])
    put(img, 16, 25, straw[2])
    put(img, 17, 25, straw[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-market-scalloped-berry-punnet (32x16)
# ---------------------------------------------------------------------------
def draw_berry(img: Image.Image, cx: int, cy: int, highlight_crown: bool = False) -> None:
    blue = RAMP["blue"]
    navy = RAMP["navy"]
    # Plump 5x4 rounded pixel berry centered around (cx, cy)
    offsets = [
        (-1, -2, blue[0]), (0, -2, blue[0]), (1, -2, blue[0]),
        (-2, -1, blue[0]), (-1, -1, blue[5]), (0, -1, blue[4]), (1, -1, blue[3]), (2, -1, blue[0]),
        (-2,  0, blue[0]), (-1,  0, blue[4]), (0,  0, blue[3]), (1,  0, blue[2]), (2,  0, blue[0]),
        (-2,  1, blue[0]), (-1,  1, blue[2]), (0,  1, blue[1]), (1,  1, blue[1]), (2,  1, blue[0]),
        (-1,  2, blue[0]), (0,  2, blue[0]), (1,  2, blue[0]),
    ]
    for dx, dy, col in offsets:
        put(img, cx + dx, cy + dy, col)
    if highlight_crown:
        put(img, cx, cy, navy[1])


def make_scalloped_berry_punnet() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    white = RAMP["white"]
    pink = RAMP["pink"]
    asphalt = RAMP["asphalt"]

    # Contact shadow under horizontal rectangular punnet base and front pink corner
    hline(img, 6, 25, 15, asphalt[1])
    hline(img, 10, 21, 15, asphalt[0])
    hline(img, 5, 6, 14, asphalt[1])
    hline(img, 25, 26, 14, asphalt[1])

    # Flap 1 (Back pointed scalloped white paper flap crowning behind the berries)
    hline(img, 15, 16, 0, white[0])
    put(img, 14, 1, white[0])
    put(img, 15, 1, white[6])
    put(img, 16, 1, white[5])
    put(img, 17, 1, white[0])

    hline(img, 11, 13, 2, white[0])
    put(img, 14, 2, white[6])
    put(img, 15, 2, white[6])
    put(img, 16, 2, white[5])
    put(img, 17, 2, white[4])
    hline(img, 18, 20, 2, white[0])

    hline(img, 9, 10, 3, white[0])
    hline(img, 11, 15, 3, white[5])
    hline(img, 16, 19, 3, white[4])
    put(img, 20, 3, white[3])
    hline(img, 21, 22, 3, white[0])

    hline(img, 7, 24, 4, white[0])
    hline(img, 8, 15, 4, white[4])
    hline(img, 16, 23, 4, white[3])

    # Flap 2 (Left pointed scalloped white paper flap flaring out to x=1, y=7)
    left_rows = [
        (4, 6, 8, [white[0], white[0], white[0]]),
        (5, 4, 8, [white[0], white[0], white[6], white[6], white[5]]),
        (6, 2, 8, [white[0], white[0], white[6], white[6], white[5], white[5], white[4]]),
        (7, 1, 7, [white[0], white[6], white[6], white[5], white[5], white[4], white[3]]),
        (8, 2, 7, [white[0], white[0], white[5], white[4], white[3], white[2]]),
        (9, 4, 6, [white[0], white[0], white[2]]),
    ]
    for y, x0, x1, cols in left_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            put(img, x, y, cols[i])

    # Flap 3 (Right pointed scalloped white paper flap flaring out to x=30, y=7)
    right_rows = [
        (4, 23, 25, [white[0], white[0], white[0]]),
        (5, 23, 27, [white[4], white[5], white[5], white[0], white[0]]),
        (6, 23, 29, [white[3], white[4], white[4], white[5], white[5], white[0], white[0]]),
        (7, 24, 30, [white[2], white[3], white[4], white[4], white[5], white[4], white[0]]),
        (8, 24, 29, [white[1], white[2], white[3], white[3], white[0], white[0]]),
        (9, 25, 27, [white[1], white[0], white[0]]),
    ]
    for y, x0, x1, cols in right_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            put(img, x, y, cols[i])

    # Shaded interior basin of the open white punnet before packing berries
    for y in range(5, 10):
        put(img, 6, y, white[0])
        hline(img, 7, 15, y, white[2])
        hline(img, 16, 24, y, white[1])
        put(img, 25, y, white[0])

    # Mound of plump blue berries (3 overlapping 3/4 depth rows)
    back_berries = [(10, 5, False), (14, 4, False), (18, 4, False), (21, 5, False)]
    mid_berries = [(9, 6, False), (12, 6, True), (16, 5, False), (19, 6, True), (22, 6, False)]
    front_berries = [(10, 8, True), (14, 8, False), (17, 8, True), (21, 8, False)]
    for cx, cy, crown in back_berries + mid_berries + front_berries:
        draw_berry(img, cx, cy, highlight_crown=crown)

    # Low white paper punnet front wall (strict 3/4 horizontal base, scalloped upper lip)
    for y in range(9, 14):
        put(img, 6, y, white[0])
        put(img, 25, y, white[0])
    hline(img, 7, 24, 14, white[0])

    # Scalloped white front rim & pleated vertical front face flanking the pink fold
    for x in range(7, 25):
        scallop_hi = (x % 3 != 1)
        if x < 12:
            put(img, x, 9, white[6] if scallop_hi else white[4])
        elif x > 19:
            put(img, x, 9, white[4] if scallop_hi else white[2])

        for y in range(10, 14):
            if x < 16:
                c = white[5] if x in (7, 8, 10) else white[4]
                if y == 13:
                    c = white[3]
            else:
                c = white[3] if x in (20, 21, 23) else white[2]
                if y == 13:
                    c = white[1]
            put(img, x, y, c)

    # Flap 4 (Front pointed flap: folded pink corner facing forward)
    # Cast a 1px soft crease shadow onto the white front wall alongside the pink fold
    for step, y in enumerate(range(10, 14)):
        xl = 11 + step
        xr = 20 - step
        if xl - 1 >= 7:
            put(img, xl - 1, y, white[2])
        if xr + 1 <= 24:
            put(img, xr + 1, y, white[1])

    # Crisp forward-facing folded pink triangle (y=9..14, tapering 12 -> 2 px)
    put(img, 10, 9, pink[0])
    hline(img, 11, 15, 9, pink[5])
    hline(img, 16, 20, 9, pink[4])
    put(img, 21, 9, pink[0])

    for step, y in enumerate(range(10, 14)):
        xl = 11 + step
        xr = 20 - step
        put(img, xl, y, pink[0])
        put(img, xr, y, pink[0])
        for x in range(xl + 1, xr):
            if x <= 15:
                col = pink[4] if y <= 11 else pink[3]
            else:
                col = pink[3] if y <= 11 else pink[2]
            put(img, x, y, col)

    hline(img, 15, 16, 14, pink[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-market-fan-wafer-tin (32x32)
# ---------------------------------------------------------------------------
def draw_fan_wafer(
    img: Image.Image,
    px: float,
    py: float,
    r_outer: float,
    r_inner: float,
    ang_center_deg: float,
    half_span_deg: float,
    num_scallops: int = 4,
    shade_bias: int = 0,
) -> None:
    cha = RAMP["cha"]
    cream = RAMP["cream"]
    w_img, h_img = img.size
    raw_mask = [[False] * w_img for _ in range(h_img)]
    meta = [[(0.0, 0.0, 0.0)] * w_img for _ in range(h_img)]

    for y in range(h_img):
        for x in range(w_img):
            dx = x - px
            dy = y - py
            if dy >= 0:
                continue
            r = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx))
            u = (ang - ang_center_deg) / half_span_deg
            if -1.0 <= u <= 1.0:
                t = (u + 1.0) * 0.5 * num_scallops
                t_clamped = min(num_scallops - 1e-6, max(0.0, t))
                frac = t_clamped - math.floor(t_clamped)
                lobe = math.sin(frac * math.pi)
                r_max = r_outer - 1.55 + 1.55 * lobe
                if r_inner <= r <= r_max:
                    raw_mask[y][x] = True
                    meta[y][x] = (r, r_max, t_clamped)

    # Prune isolated 1px spurs so the 1px pixel-art outline is clean
    mask = [[False] * w_img for _ in range(h_img)]
    for y in range(h_img):
        for x in range(w_img):
            if not raw_mask[y][x]:
                continue
            nbrs = 0
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w_img and 0 <= ny < h_img and raw_mask[ny][nx]:
                    nbrs += 1
            if nbrs >= 2:
                mask[y][x] = True

    for y in range(h_img):
        for x in range(w_img):
            if not mask[y][x]:
                continue
            is_outline = (
                x == 0
                or x == w_img - 1
                or y == 0
                or y == h_img - 1
                or not (mask[y - 1][x] and mask[y + 1][x] and mask[y][x - 1] and mask[y][x + 1])
            )
            if is_outline:
                put(img, x, y, cha[0])
                continue

            r, r_max, t_val = meta[y][x]
            u_norm = t_val / num_scallops  # 0.0 left .. 1.0 right

            # 3/4 top scalloped wafer edge thickness (1-2px bright rim right below top outline)
            top_rim = (not mask[y - 1][x]) or (y >= 2 and not mask[y - 2][x] and r > r_max - 2.1)
            if top_rim and r >= r_outer - 3.0:
                if u_norm < 0.55 and shade_bias == 0:
                    put(img, x, y, cream[6])
                elif u_norm < 0.78:
                    put(img, x, y, cha[7])
                else:
                    put(img, x, y, cha[6])
                continue

            # Radiating fan ribs aligned with internal scallop cusps (t = 1, 2, 3)
            nearest_cusp = round(t_val)
            on_rib = (1 <= nearest_cusp <= num_scallops - 1) and (abs(t_val - nearest_cusp) < 0.11)

            if y >= 16:
                shade = 3 if u_norm > 0.5 else 4
            elif y >= 13:
                shade = 4 if u_norm > 0.55 else 5
            else:
                if u_norm < 0.36:
                    shade = 7 if ((x + y) % 2 == 0) else 6
                elif u_norm < 0.72:
                    shade = 6 if ((x + y) % 2 == 0) else 5
                else:
                    shade = 5 if ((x + y) % 2 == 0) else 4

            if on_rib:
                shade = max(3, shade - 1)

            shade = max(2, min(7, shade - shade_bias))
            put(img, x, y, cha[shade])


def make_fan_wafer_tin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = RAMP["steel"]
    blue = RAMP["blue"]
    cream = RAMP["cream"]
    asphalt = RAMP["asphalt"]

    # Semicircular front rim profile across x = 2..29 (straight back chord at y=13)
    y_rim = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim[x] = int(round(13.5 + 7.5 * arc))

    wall_h = 7
    y_bot = {x: y_rim[x] + wall_h for x in range(2, 30)}

    # 1. Soft ground contact shadow beneath the curved semicircular tin base
    for x in range(3, 29):
        yb = y_bot[x]
        put(img, x, yb + 1, asphalt[0] if 6 <= x <= 25 else asphalt[1])
        if 7 <= x <= 24 and yb + 2 < 32:
            put(img, x, yb + 2, asphalt[1])

    # 2. Straight back metallic chord & open semicircular tin interior cavity
    hline(img, 2, 29, 12, steel[0])
    for x in range(2, 30):
        if x in (2, 29):
            put(img, x, 13, steel[0])
        elif x < 15:
            put(img, x, 13, steel[5])
        elif x < 24:
            put(img, x, 13, steel[4])
        else:
            put(img, x, 13, steel[3])

        for y in range(14, y_rim[x] + 1):
            if x in (2, 29):
                put(img, x, y, steel[0])
            elif y == 14:
                put(img, x, y, steel[1])
            else:
                # Top-left light illuminates the curved inner-right tin wall
                if x < 11:
                    col = steel[1]
                elif x < 20:
                    col = steel[0]
                elif x < 25:
                    col = steel[2]
                else:
                    col = steel[3]
                put(img, x, y, col)

    # Small cream parchment bakery liner corners visible inside the open semicircular corners
    for x, y in ((3, 14), (4, 14), (5, 14), (3, 15), (4, 15)):
        put(img, x, y, cream[5] if x == 3 else cream[4])
    for x, y in ((26, 14), (27, 14), (28, 14), (27, 15), (28, 15)):
        put(img, x, y, cream[4] if x == 28 else cream[3])

    # 3. Three broad fan-shaped wafers standing on edge inside the open tin
    # Back-center wafer rises highest; front-left and front-right flank forward in 3/4 depth
    draw_fan_wafer(
        img,
        px=15.5,
        py=17.0,
        r_outer=14.6,
        r_inner=3.0,
        ang_center_deg=-90.0,
        half_span_deg=33.0,
        num_scallops=4,
        shade_bias=0,
    )
    draw_fan_wafer(
        img,
        px=9.8,
        py=20.4,
        r_outer=14.0,
        r_inner=3.0,
        ang_center_deg=-97.0,
        half_span_deg=31.0,
        num_scallops=4,
        shade_bias=0,
    )
    draw_fan_wafer(
        img,
        px=21.2,
        py=20.4,
        r_outer=14.0,
        r_inner=3.0,
        ang_center_deg=-83.0,
        half_span_deg=31.0,
        num_scallops=4,
        shade_bias=1,
    )

    # 4. Semicircular rolled steel front rim & glossy low blue painted tin front wall
    for x in range(2, 30):
        yr = y_rim[x]
        yb = y_bot[x]

        if x in (2, 29):
            put(img, x, yr, steel[0])
            for y in range(yr + 1, yb + 1):
                put(img, x, y, blue[0])
            continue

        # Crisp dark inner seam behind the rolled front steel lip
        if 4 <= x <= 27:
            put(img, x, yr - 1, steel[0])

        # Rolled silver tin rim following the semicircular arc
        if 6 <= x <= 11:
            rim_col = steel[6]
        elif x <= 17:
            rim_col = steel[5]
        elif x <= 23:
            rim_col = steel[4]
        else:
            rim_col = steel[3]
        put(img, x, yr, rim_col)

        # Cylindrical top-left lighting across the curved blue tin front face
        if x <= 4:
            base_b = 2
        elif x <= 6:
            base_b = 4
        elif x <= 10:
            base_b = 5
        elif x <= 14:
            base_b = 4
        elif x <= 19:
            base_b = 3
        elif x <= 24:
            base_b = 2
        else:
            base_b = 1

        for dy in range(1, wall_h):
            y = yr + dy
            if dy == 1:
                b_idx = max(1, base_b - 1)
            elif dy == 2:
                b_idx = min(5, base_b + (1 if 5 <= x <= 14 else 0))
            elif dy in (3, 4):
                b_idx = base_b
            elif dy == 5:
                # Subtle stamped horizontal bead along the curved blue tin front
                b_idx = min(5, base_b + 1) if x <= 18 else base_b
            else:
                b_idx = max(1, base_b - 1)
            put(img, x, y, blue[b_idx])

        # Bottom outline of the semicircular blue tin
        put(img, x, yb, blue[0])

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pineapple-leaf-brooms", (32, 48), make_pineapple_leaf_brooms()),
        ("fa-market-scalloped-berry-punnet", (32, 16), make_scalloped_berry_punnet()),
        ("fa-market-fan-wafer-tin", (32, 32), make_fan_wafer_tin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()