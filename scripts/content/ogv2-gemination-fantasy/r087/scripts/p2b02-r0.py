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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def put_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def clear_px(img: Image.Image, x: int, y: int) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def hline(img: Image.Image, x0: int, x1: int, y: int, hex_color: str) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, hex_color)


def vline(img: Image.Image, x: int, y0: int, y1: int, hex_color: str) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, hex_color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, hex_color: str) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(hex_color))


def stamp_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, str],
    clear_char: str | None = None,
) -> None:
    width = len(rows[0])
    for dy, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Grid row {dy} has width {len(row)}, expected {width}")
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if clear_char is not None and ch == clear_char:
                clear_px(img, x0 + dx, y0 + dy)
            else:
                put_px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_bolster(
    img: Image.Image,
    x0: int,
    y_top: int,
    stripe_ramp: list[str],
) -> None:
    c = PALETTE["cream"]
    s = stripe_ramp  # [darkest_pinch, shadow, mid, lit, bright]

    # Far rounded crown of the crosswise bolster (above far wheelbarrow rim)
    hline(img, x0 + 2, x0 + 5, y_top, c[0])

    put_px(img, x0 + 1, y_top + 1, c[0])
    put_px(img, x0 + 2, y_top + 1, c[6])
    put_px(img, x0 + 3, y_top + 1, s[3])
    put_px(img, x0 + 4, y_top + 1, c[5])
    put_px(img, x0 + 5, y_top + 1, s[2])
    put_px(img, x0 + 6, y_top + 1, c[0])

    put_px(img, x0 + 0, y_top + 2, c[0])
    put_px(img, x0 + 1, y_top + 2, c[6])
    put_px(img, x0 + 2, y_top + 2, s[4])
    put_px(img, x0 + 3, y_top + 2, c[2])
    put_px(img, x0 + 4, y_top + 2, c[5])
    put_px(img, x0 + 5, y_top + 2, s[3])
    put_px(img, x0 + 6, y_top + 2, c[3])
    put_px(img, x0 + 7, y_top + 2, c[0])

    # Plump cylindrical top barrel running front-to-back across the cart
    for y in range(y_top + 3, 15):
        put_px(img, x0 + 0, y, c[0])
        put_px(img, x0 + 7, y, c[0])

        if y <= 9:
            put_px(img, x0 + 1, y, c[6])
            put_px(img, x0 + 2, y, s[4])
            put_px(img, x0 + 3, y, c[6])
            put_px(img, x0 + 4, y, c[5])
            put_px(img, x0 + 5, y, s[3])
            put_px(img, x0 + 6, y, c[3])
        elif y <= 13:
            put_px(img, x0 + 1, y, c[5])
            put_px(img, x0 + 2, y, s[3])
            put_px(img, x0 + 3, y, c[5])
            put_px(img, x0 + 4, y, c[4])
            put_px(img, x0 + 5, y, s[2])
            put_px(img, x0 + 6, y, c[2])
        else:
            # Subtle collar gather pinch right behind overhanging round end
            put_px(img, x0 + 1, y, c[1])
            put_px(img, x0 + 2, y, c[6])
            put_px(img, x0 + 3, y, s[3])
            put_px(img, x0 + 4, y, c[5])
            put_px(img, x0 + 5, y, c[4])
            put_px(img, x0 + 6, y, c[1])

    # Soft stuffed fabric dimple mid-barrel
    put_px(img, x0 + 1, 9, c[5])
    put_px(img, x0 + 6, 9, c[2])

    # Overhanging gathered round front end (y = 15..21) + shadow on ochre front board
    y_oct = PALETTE["yellow"]
    # Cast shadow on wheelbarrow front panel under overhanging bolster end
    put_px(img, x0 + 0, 20, y_oct[1])
    put_px(img, x0 + 7, 20, y_oct[1])
    put_px(img, x0 + 1, 21, y_oct[1])
    put_px(img, x0 + 6, 21, y_oct[1])
    hline(img, x0 + 2, x0 + 5, 22, y_oct[1])
    hline(img, x0 + 3, x0 + 4, 22, y_oct[0])

    # Round front face outline
    vline(img, x0 + 0, 15, 19, c[0])
    vline(img, x0 + 7, 15, 19, c[0])
    put_px(img, x0 + 1, 20, c[0])
    put_px(img, x0 + 6, 20, c[0])
    hline(img, x0 + 2, x0 + 5, 21, c[0])

    # Radial gathered pleats & stripe folds around central button/knot
    # y = 15
    put_px(img, x0 + 1, 15, c[5])
    put_px(img, x0 + 2, 15, s[4])
    put_px(img, x0 + 3, 15, c[6])
    put_px(img, x0 + 4, 15, c[2])
    put_px(img, x0 + 5, 15, s[3])
    put_px(img, x0 + 6, 15, c[3])

    # y = 16
    put_px(img, x0 + 1, 16, c[6])
    put_px(img, x0 + 2, 16, c[5])
    put_px(img, x0 + 3, 16, c[1])
    put_px(img, x0 + 4, 16, c[5])
    put_px(img, x0 + 5, 16, c[2])
    put_px(img, x0 + 6, 16, c[3])

    # y = 17 (top half of central gathered button at dx=3..4)
    put_px(img, x0 + 1, 17, s[3])
    put_px(img, x0 + 2, 17, c[1])
    put_px(img, x0 + 3, 17, s[4])
    put_px(img, x0 + 4, 17, s[2])
    put_px(img, x0 + 5, 17, c[4])
    put_px(img, x0 + 6, 17, s[2])

    # y = 18 (bottom half of central gathered button at dx=3..4)
    put_px(img, x0 + 1, 18, c[5])
    put_px(img, x0 + 2, 18, c[4])
    put_px(img, x0 + 3, 18, s[2])
    put_px(img, x0 + 4, 18, s[0])
    put_px(img, x0 + 5, 18, c[1])
    put_px(img, x0 + 6, 18, c[2])

    # y = 19
    put_px(img, x0 + 1, 19, c[3])
    put_px(img, x0 + 2, 19, s[2])
    put_px(img, x0 + 3, 19, c[4])
    put_px(img, x0 + 4, 19, c[1])
    put_px(img, x0 + 5, 19, s[1])
    put_px(img, x0 + 6, 19, c[2])

    # y = 20
    put_px(img, x0 + 2, 20, c[3])
    put_px(img, x0 + 3, 20, s[2])
    put_px(img, x0 + 4, 20, c[2])
    put_px(img, x0 + 5, 20, c[2])


def build_bolster_cart() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    yl = PALETTE["yellow"]
    wd = PALETTE["wood"]
    st = PALETTE["steel"]
    asp = PALETTE["asphalt"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 4, 9, 28, asp[1])
    hline(img, 2, 11, 29, asp[1])
    hline(img, 4, 9, 29, asp[0])
    hline(img, 4, 9, 30, asp[1])

    hline(img, 34, 39, 25, asp[0])
    hline(img, 33, 40, 26, asp[1])

    hline(img, 17, 36, 27, asp[1])
    hline(img, 20, 35, 28, asp[0])
    hline(img, 16, 37, 29, asp[1])
    hline(img, 29, 35, 29, asp[0])
    hline(img, 28, 36, 30, asp[1])

    # 2. Far axle bar, far handle, and far support leg (3/4 depth elements)
    hline(img, 7, 14, 14, yl[0])
    hline(img, 8, 14, 15, yl[2])
    put_px(img, 7, 15, yl[0])
    hline(img, 7, 14, 16, yl[0])

    # Far handle (higher Y for 3/4 perspective)
    hline(img, 37, 41, 11, yl[0])
    hline(img, 37, 41, 12, yl[3])
    hline(img, 37, 41, 13, yl[0])
    hline(img, 41, 42, 10, yl[0])
    hline(img, 41, 42, 11, yl[3])
    hline(img, 41, 42, 12, yl[0])
    hline(img, 43, 45, 10, wd[0])
    hline(img, 43, 44, 11, wd[4])
    put_px(img, 45, 11, wd[0])
    hline(img, 43, 45, 12, wd[0])

    # Far support leg
    fill_rect(img, 35, 18, 38, 25, yl[0])
    vline(img, 36, 19, 24, yl[2])
    vline(img, 37, 19, 24, yl[1])

    # 3. Spoked wooden wheel with iron tire (12x16 at x=1..12, y=13..28)
    wheel_grid = [
        "...SSSSSS...",
        "..SLLLLmSS..",
        ".SLHBBBYoSS.",
        ".SLBOOYOOdS.",
        "SLBO.OYO.OdS",
        "SLYO.OYO.OdS",
        "SLYOOSSSOOdS",
        "SmYYSHmsYodS",
        "SmooSmssdodS",
        "SmoOOSSSOOdS",
        "SmoO.OoO.OdS",
        "SsoO.OdO.OsS",
        ".SsoOOdOOdS.",
        ".SsoddddodS.",
        "..SssssssS..",
        "...SSSSSS...",
    ]
    wheel_map = {
        "S": st[0],
        "s": st[2],
        "m": st[3],
        "L": st[4],
        "H": st[5],
        "O": yl[0],
        "d": yl[1],
        "o": yl[2],
        "Y": yl[3],
        "B": yl[4],
    }
    stamp_grid(img, 1, 13, wheel_grid, wheel_map)

    # 4. Ochre wheelbarrow tray back wall, interior & slanted end-boards
    hline(img, 11, 38, 6, yl[0])
    hline(img, 11, 37, 7, yl[4])
    put_px(img, 38, 7, yl[0])
    fill_rect(img, 11, 8, 38, 15, yl[1])

    # Left slanted headboard (sunlit 3/4 side rim & outer cheek)
    for dy, y in enumerate(range(7, 16)):
        xl = 10 if dy < 5 else 11
        put_px(img, xl, y, yl[0])
        put_px(img, xl + 1, y, yl[5] if dy < 4 else yl[4])
        put_px(img, xl + 2, y, yl[4] if dy < 6 else yl[3])
        put_px(img, xl + 3, y, yl[0])
    for y in range(16, 23):
        xl = 11 if y < 19 else 12
        put_px(img, xl, y, yl[0])
        put_px(img, xl + 1, y, yl[3])

    # Right slanted tailboard (shaded 3/4 side rim)
    for dy, y in enumerate(range(7, 16)):
        xr = 38 if dy < 3 else 39
        put_px(img, xr - 2, y, yl[0])
        put_px(img, xr - 1, y, yl[3] if dy < 4 else yl[2])
        put_px(img, xr, y, yl[0])
    for y in range(16, 23):
        xr = 39 if y < 21 else 38
        put_px(img, xr - 1, y, yl[1])
        put_px(img, xr, y, yl[0])

    # 5. Near axle fork, near leg + diagonal brace, near handle
    hline(img, 7, 13, 20, yl[0])
    hline(img, 11, 13, 20, yl[4])
    hline(img, 7, 13, 21, yl[3])
    hline(img, 7, 13, 22, yl[0])
    # Central iron axle cap
    put_px(img, 6, 19, st[0])
    put_px(img, 7, 19, st[0])
    put_px(img, 5, 20, st[0])
    put_px(img, 6, 20, st[5])
    put_px(img, 7, 20, st[3])
    put_px(img, 5, 21, st[0])
    put_px(img, 6, 21, st[2])
    put_px(img, 7, 21, st[0])
    put_px(img, 6, 22, st[0])

    # Near support leg & diagonal strut
    for i in range(5):
        bx = 27 + i
        by = 24 + (i * 3) // 4
        put_px(img, bx, by - 1, yl[0])
        put_px(img, bx, by, yl[2])
        put_px(img, bx, by + 1, yl[0])
    fill_rect(img, 31, 23, 34, 29, yl[0])
    vline(img, 32, 24, 27, yl[3])
    vline(img, 33, 24, 27, yl[2])
    put_px(img, 32, 28, st[3])
    put_px(img, 33, 28, st[1])

    # Near handle (lower Y for near side of 3/4 view)
    hline(img, 38, 42, 18, yl[0])
    hline(img, 38, 42, 19, yl[4])
    hline(img, 38, 42, 20, yl[2])
    hline(img, 38, 42, 21, yl[0])

    hline(img, 42, 43, 17, yl[0])
    hline(img, 42, 43, 18, yl[4])
    hline(img, 42, 43, 19, yl[2])
    hline(img, 42, 43, 20, yl[0])

    hline(img, 44, 46, 17, wd[0])
    hline(img, 44, 45, 18, wd[5])
    put_px(img, 46, 18, wd[0])
    hline(img, 44, 45, 19, wd[3])
    put_px(img, 46, 19, wd[0])
    hline(img, 44, 46, 20, wd[0])

    # 6. Ochre tray front wall with plank seam and steel corner brackets
    hline(img, 12, 38, 15, yl[0])
    hline(img, 12, 25, 16, yl[4])
    hline(img, 26, 37, 16, yl[3])
    put_px(img, 12, 16, yl[5])

    for y in range(17, 24):
        for x in range(13, 38):
            if y == 20:
                col = yl[1]
            elif y == 21 and x < 25:
                col = yl[4]
            elif y == 23:
                col = yl[1]
            else:
                col = yl[3] if x < 26 else yl[2]
            put_px(img, x, y, col)

    hline(img, 13, 37, 24, yl[0])
    put_px(img, 12, 23, yl[0])
    put_px(img, 38, 23, yl[0])

    # Iron corner straps on front wall
    for y in range(16, 23):
        put_px(img, 12, y, st[0])
        put_px(img, 13, y, st[4] if y in (17, 21) else st[2])
        put_px(img, 37, y, st[3] if y in (17, 21) else st[1])
        put_px(img, 38, y, st[0])

    # 7. Three plump striped bolsters crosswise, overhanging near side
    red_s = [
        PALETTE["red"][1],
        PALETTE["red"][2],
        PALETTE["red"][3],
        PALETTE["red"][4],
        PALETTE["red"][5],
    ]
    blue_s = [
        PALETTE["blue"][0],
        PALETTE["blue"][1],
        PALETTE["blue"][2],
        PALETTE["blue"][3],
        PALETTE["blue"][4],
    ]
    teal_s = [
        PALETTE["teal"][0],
        PALETTE["teal"][1],
        PALETTE["teal"][2],
        PALETTE["teal"][3],
        PALETTE["teal"][4],
    ]

    draw_bolster(img, 14, 3, red_s)
    draw_bolster(img, 22, 2, blue_s)
    draw_bolster(img, 30, 3, teal_s)

    return img


def build_bread_ladder() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wd = PALETTE["wood"]
    yl = PALETTE["yellow"]
    og = PALETTE["orange"]
    asp = PALETTE["asphalt"]

    # 1. Ground contact shadows under plank foot & rear freestanding easel leg
    hline(img, 25, 30, 41, asp[1])
    hline(img, 26, 29, 41, asp[0])
    hline(img, 26, 29, 42, asp[1])

    hline(img, 3, 25, 45, asp[0])
    put_px(img, 3, 45, asp[1])
    put_px(img, 25, 45, asp[1])
    hline(img, 4, 24, 46, asp[1])

    # 2. Freestanding rear easel prop leg & horizontal cross-brace
    hline(img, 24, 28, 28, wd[0])
    hline(img, 24, 27, 29, wd[3])
    hline(img, 24, 28, 30, wd[0])

    for y in range(14, 41):
        # Prop leg slants out from x=24..26 at y=14 to x=27..29 at y=40
        lx = 24 + ((y - 14) * 3) // 26
        put_px(img, lx, y, wd[0])
        put_px(img, lx + 1, y, wd[2] if y < 28 else wd[1])
        put_px(img, lx + 2, y, wd[4] if y < 26 else wd[3])
        put_px(img, lx + 3, y, wd[0])
    hline(img, 27, 30, 40, wd[0])

    # 3. Thick freestanding sloped timber plank (x = 3..25, y = 4..45)
    # Top end-grain bevel plane (clearly visible 3/4 top surface)
    hline(img, 4, 23, 4, wd[0])
    hline(img, 4, 23, 5, wd[5])
    hline(img, 4, 9, 5, wd[6])
    put_px(img, 3, 5, wd[0])
    put_px(img, 24, 5, wd[0])
    hline(img, 4, 23, 6, wd[4])
    put_px(img, 3, 6, wd[0])
    put_px(img, 24, 6, wd[2])
    put_px(img, 25, 6, wd[0])

    # Main sloped front plane + right side thickness
    rng = random.Random(101)
    for y in range(7, 43):
        put_px(img, 3, y, wd[0])
        put_px(img, 4, y, wd[4] if y < 25 else wd[3])
        for x in range(5, 23):
            base = wd[3] if (x + y // 3) < 23 else wd[2]
            if x in (6, 20) and (y % 7 in (1, 2)):
                base = wd[4] if x == 6 else wd[1]
            elif rng.random() < 0.06:
                base = wd[2]
            put_px(img, x, y, base)
        put_px(img, 23, y, wd[1])
        put_px(img, 24, y, wd[2] if y < 18 else wd[1])
        put_px(img, 25, y, wd[0])

    # Bottom foot bevel of sloped plank
    put_px(img, 3, 43, wd[0])
    hline(img, 4, 15, 43, wd[5])
    hline(img, 16, 22, 43, wd[4])
    put_px(img, 23, 43, wd[1])
    put_px(img, 24, 43, wd[1])
    put_px(img, 25, 43, wd[0])

    put_px(img, 3, 44, wd[0])
    hline(img, 4, 15, 44, wd[2])
    hline(img, 16, 23, 44, wd[1])
    put_px(img, 24, 44, wd[0])
    put_px(img, 25, 44, wd[0])
    hline(img, 4, 23, 45, wd[0])

    # 4. Carved horizontal slots across the sloped plank
    slot_ys = [13, 27, 41]
    for sy in slot_ys:
        hline(img, 5, 21, sy, wd[0])
        hline(img, 5, 21, sy - 1, wd[1])
        hline(img, 5, 13, sy + 1, wd[5])
        hline(img, 14, 21, sy + 1, wd[4])

    # 5. Three large golden ring rusks leaning in the slots, with daylight holes
    rusk_grid = [
        ".....KKKKKKK.....",
        "...KKHHLLLBBKK...",
        "..KHHLtLLLBBggD..",
        ".KHLBYYYYtBBgggD.",
        "KHLBYtcDDDBBYggcD",
        "KHBBYDD   DLBgtcD",
        "KLBYtD     DLYgcD",
        "KLYYYD     DBggcD",
        "KBBYYDD   DLYgtcD",
        ".KBYgYYDDDLYYgcD.",
        "..KBgYtLLBgtgcD..",
        "...DccgggggccD...",
        ".....DDDDDDD.....",
    ]
    rusk_map = {
        "K": yl[0],
        "D": og[0],
        "c": og[1],
        "t": og[2],
        "g": og[3],
        "Y": yl[3],
        "B": og[4],
        "L": yl[4],
        "H": yl[5],
    }

    rusk_tops = [1, 15, 29]
    for idx, ry in enumerate(rusk_tops):
        # Cast shadow of leaning ring rusk onto right side of sloped plank
        for dy in range(4, 12):
            py = ry + dy
            if 7 <= py <= 42:
                put_px(img, 22, py, wd[1])
                if 5 <= dy <= 10:
                    put_px(img, 21, py, wd[0])

        stamp_grid(img, 5, ry, rusk_grid, rusk_map, clear_char=" ")

        # Vary rusk docking pinpricks subtly per loaf for handcrafted detail
        if idx == 1:
            put_px(img, 5 + 3, ry + 4, og[2])
            put_px(img, 5 + 12, ry + 9, og[2])
        elif idx == 2:
            put_px(img, 5 + 6, ry + 2, og[2])
            put_px(img, 5 + 13, ry + 6, og[2])

        # Wooden front retaining lip of the carved slot overlapping rusk bottom
        lip_y = ry + 13
        hline(img, 8, 13, lip_y, wd[5])
        hline(img, 14, 18, lip_y, wd[4])
        hline(img, 9, 17, lip_y - 1, wd[0])

    return img


def build_scallop_linen_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cr = PALETTE["cream"]
    bl = PALETTE["blue"]
    asp = PALETTE["asphalt"]

    grid = [
        "................................",
        ".......0000...0000...0000.......",
        "......066540.066540.055430......",
        ".....0665543056654304554320.....",
        ".....0566653256665324555430.....",
        ".....0610014361001435100130.....",
        ".....0511225451122544112230.....",
        "....063112234311223431122330....",
        "..BB066555544445544443333220BB..",
        ".Bhl021112111211121112111110dmB.",
        ".Bhl055555444444433333222210dmB.",
        ".Bhld0000000000000000000000ddmB.",
        ".BhhhhllllllllllllmmmmmmmmmmbbB.",
        ".BbbbbbbbbmmmbbbbbbbbbbdddddddB.",
        "..BBBBBBBBBBBBBBBBBBBBBBBBBBBBs.",
        "...ssSSSSSSSSSSSSSSSSSSSSSSss...",
    ]
    cmap = {
        "0": cr[0],
        "1": cr[1],
        "2": cr[2],
        "3": cr[3],
        "4": cr[4],
        "5": cr[5],
        "6": cr[6],
        "B": bl[0],
        "d": bl[1],
        "b": bl[2],
        "m": bl[3],
        "l": bl[4],
        "h": bl[5],
        "S": asp[0],
        "s": asp[1],
    }
    stamp_grid(img, 0, 0, grid, cmap)
    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-bolster-cart", (48, 32), build_bolster_cart()),
        ("fa-market-bread-ladder", (32, 48), build_bread_ladder()),
        ("fa-market-scallop-linen-stack", (32, 16), build_scallop_linen_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()