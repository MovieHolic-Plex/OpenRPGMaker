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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, col)


def bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def draw_ice_laced_wagon_wheel() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Opaque soft contact shadow beneath the ice block
    hline(img, 4, 27, 30, c("tile", 0))
    hline(img, 7, 24, 30, c("ink", 0))
    hline(img, 2, 29, 29, c("tile", 1))
    hline(img, 4, 27, 29, c("ink", 0))
    px(img, 1, 27, c("tile", 1))
    px(img, 30, 27, c("tile", 1))

    # 2. Faceted 3/4 top-down blue ice slab (top plane + chunky front cliff face)
    top_y = {}
    ridge_y = {}
    bot_y = {}
    for x in range(1, 31):
        if x in (1, 30):
            top_y[x], ridge_y[x], bot_y[x] = 20, 22, 26
        elif x in (2, 29):
            top_y[x], ridge_y[x], bot_y[x] = 19, 22, 27
        elif x in (3, 28):
            top_y[x], ridge_y[x], bot_y[x] = 18, 23, 27
        elif x in (4, 5, 26, 27):
            top_y[x], ridge_y[x], bot_y[x] = 17, 23, 28
        elif x in (6, 7, 8, 9, 10, 11, 20, 21, 22, 23, 24, 25):
            top_y[x], ridge_y[x], bot_y[x] = 16, 24, 28
        else:
            top_y[x], ridge_y[x], bot_y[x] = 16, 25, 29

    for x in range(1, 31):
        # Top plane of blue ice
        for y in range(top_y[x], ridge_y[x] + 1):
            if x < 10:
                col = c("glass", 5) if (x + y) % 5 != 0 else c("blue", 5)
            elif x < 21:
                col = c("glass", 4) if y >= 20 else c("blue", 4)
            else:
                col = c("glass", 3) if y >= 20 else c("blue", 3)
            px(img, x, y, col)

        # Front vertical cliff face of blue ice
        for y in range(ridge_y[x] + 1, bot_y[x] + 1):
            if x < 9:
                col = c("glass", 3) if y <= ridge_y[x] + 2 else c("blue", 2)
            elif x < 15:
                col = c("blue", 3) if y <= ridge_y[x] + 2 else c("glass", 2)
            elif x < 21:
                col = c("glass", 2) if y <= ridge_y[x] + 2 else c("blue", 1)
            else:
                col = c("blue", 2) if y == ridge_y[x] + 1 else c("glass", 1)
            px(img, x, y, col)

    # Diagonal frost facets on ice top surface
    for dx, dy in bresenham(4, 21, 9, 18):
        px(img, dx, dy, c("glass", 6))
    for dx, dy in bresenham(22, 23, 27, 19):
        px(img, dx, dy, c("glass", 4))

    # Refracted silhouette of the submerged lower half of the wagon wheel inside the blue ice
    cx, cy = 15.5, 19.5
    for y in range(21, 28):
        for x in range(4, 28):
            dist = math.hypot(x - cx, (y - cy) * 1.15)
            in_sub_rim = 8.4 <= dist <= 11.6
            in_sub_spoke = (
                abs((x - cx) + (y - cy) * 0.7) < 1.0
                or abs((x - cx) - (y - cy) * 0.7) < 1.0
                or abs(x - cx) < 1.1
            ) and dist < 8.8
            if in_sub_rim or in_sub_spoke:
                if y <= ridge_y.get(x, 24):
                    px(img, x, y, c("blue", 2) if x < 18 else c("glass", 2))
                elif y < bot_y.get(x, 28):
                    px(img, x, y, c("glass", 1) if x < 18 else c("blue", 0))

    # Specular 3/4 ice ridge highlight & vertical crystal facet ribs
    for x in range(2, 30):
        ry = ridge_y[x]
        if x <= 16:
            px(img, x, ry, c("glass", 6))
        elif x <= 24:
            px(img, x, ry, c("glass", 5))
        else:
            px(img, x, ry, c("glass", 4))

    vline(img, 9, ridge_y[9] + 1, bot_y[9] - 1, c("glass", 4))
    vline(img, 15, ridge_y[15] + 1, bot_y[15] - 1, c("glass", 3))
    vline(img, 21, ridge_y[21] + 1, bot_y[21] - 1, c("blue", 2))

    # Ice material outline (glass[0])
    for x in range(1, 31):
        px(img, x, top_y[x], c("glass", 0))
        px(img, x, bot_y[x], c("glass", 0))
        if x > 1:
            for y in range(min(top_y[x], top_y[x - 1]), max(top_y[x], top_y[x - 1]) + 1):
                px(img, x if top_y[x] > top_y[x - 1] else x - 1, y, c("glass", 0))
            for y in range(min(bot_y[x], bot_y[x - 1]), max(bot_y[x], bot_y[x - 1]) + 1):
                px(img, x if bot_y[x] < bot_y[x - 1] else x - 1, y, c("glass", 0))
    vline(img, 1, top_y[1], bot_y[1], c("glass", 0))
    vline(img, 30, top_y[30], bot_y[30], c("glass", 0))

    # 3. Standing Red Wagon Wheel (upper half rising out of the blue ice)
    def embed_line(x: int) -> int:
        if x <= 7 or x >= 24:
            return 20
        return 21

    # 3/4 top/back tread thickness of wheel rim (iron tire + back wood edge)
    cy_back = 17.6
    for y in range(4, 21):
        for x in range(3, 29):
            if y > embed_line(x):
                continue
            d_back = math.hypot(x - cx, y - cy_back)
            d_front = math.hypot(x - cx, y - cy)
            if 9.2 <= d_back <= 12.3 and d_front > 11.4:
                if d_back >= 11.4:
                    px(img, x, y, c("steel", 0))
                elif d_back >= 10.4:
                    px(img, x, y, c("steel", 4) if x < 16 else c("steel", 2))
                else:
                    px(img, x, y, c("red", 2) if x < 16 else c("red", 1))

    # Inner 3D depth lip visible along the open spokes/rim
    for y in range(9, 21):
        for x in range(5, 27):
            if y > embed_line(x):
                continue
            d_inner_back = math.hypot(x - cx, y - (cy - 1.2))
            d_front = math.hypot(x - cx, y - cy)
            if 8.5 <= d_front <= 9.2 and 7.8 <= d_inner_back <= 9.2:
                px(img, x, y, c("red", 1))

    # 6 spokes at 180, 144, 108, 72, 36, 0 degrees creating 5 alternating gaps
    spoke_angles_deg = [180, 144, 108, 72, 36, 0]
    spoke_pixels = set()
    for ang in spoke_angles_deg:
        rad = math.radians(ang)
        x0 = round(cx + 2.4 * math.cos(rad))
        y0 = round(cy - 2.4 * math.sin(rad))
        x1 = round(cx + 9.6 * math.cos(rad))
        y1 = round(cy - 9.6 * math.sin(rad))
        pts = bresenham(x0, y0, x1, y1)
        for sx, sy in pts:
            if sy <= embed_line(sx):
                spoke_pixels.add((sx, sy))
                if ang in (180, 0):
                    if sy - 1 <= embed_line(sx):
                        spoke_pixels.add((sx, sy - 1))
                elif ang in (144, 108):
                    spoke_pixels.add((sx + 1, sy))
                else:
                    spoke_pixels.add((sx - 1, sy))

    # Outline spokes with red[0] where touching empty space, then fill core
    for sx, sy in spoke_pixels:
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (nx, ny) not in spoke_pixels and ny <= embed_line(nx):
                d_n = math.hypot(nx - cx, ny - cy)
                if 3.0 < d_n < 8.9:
                    px(img, nx, ny, c("red", 0))

    for sx, sy in spoke_pixels:
        shade = c("red", 4) if sx < 16 else c("red", 3)
        if sy >= 19 and sx >= 19:
            shade = c("red", 2)
        px(img, sx, sy, shade)

    # Thick icicles filling alternate gaps between spokes:
    # Gap 1 (left: 144..180 deg), Gap 3 (top-center: 72..108 deg), Gap 5 (right: 0..36 deg)
    # Gap 2 (upper-left) and Gap 4 (upper-right) remain open transparent windows!
    icicle_columns = [
        # Gap 1 (left)
        (7, 14, 18, "L"),
        (8, 14, 18, "M"),
        (9, 15, 18, "R"),
        (10, 15, 18, "L"),
        (11, 16, 17, "R"),
        # Gap 3 (top-center)
        (13, 10, 14, "L"),
        (14, 10, 15, "R"),
        (15, 10, 16, "L"),
        (16, 10, 16, "M"),
        (17, 10, 14, "L"),
        (18, 10, 14, "R"),
        # Gap 5 (right)
        (20, 16, 17, "L"),
        (21, 15, 18, "R"),
        (22, 15, 18, "L"),
        (23, 14, 18, "M"),
        (24, 14, 18, "R"),
    ]
    icicle_set = set()
    for ix, iy0, iy1, _ in icicle_columns:
        for iy in range(iy0, iy1 + 1):
            icicle_set.add((ix, iy))

    for ix, iy0, iy1, role in icicle_columns:
        for iy in range(iy0, iy1 + 1):
            if iy == iy1:
                col = c("glass", 5) if role == "L" else c("blue", 3)
            elif role == "L":
                col = c("coolwhite", 5) if iy <= iy0 + 2 else c("glass", 6)
            elif role == "M":
                col = c("glass", 5) if ix < 18 else c("glass", 4)
            else:
                col = c("blue", 4) if iy <= iy0 + 1 else c("glass", 3)
            px(img, ix, iy, col)
        # Crisp dark blue tip/outline pixel at bottom of icicle spike
        if (ix, iy1 + 1) not in icicle_set and iy1 + 1 <= embed_line(ix):
            d_tip = math.hypot(ix - cx, (iy1 + 1) - cy)
            if d_tip > 3.2 and (ix, iy1 + 1) not in spoke_pixels:
                px(img, ix, iy1 + 1, c("glass", 0))

    # Carve clean open windows in Gap 2 (upper-left) and Gap 4 (upper-right) to guarantee crispness
    open_gap_coords = [
        (10, 12), (11, 12), (10, 13), (11, 13), (12, 13), (11, 14),
        (21, 12), (20, 12), (21, 13), (20, 13), (19, 13), (20, 14),
    ]
    for ox, oy in open_gap_coords:
        px(img, ox, oy, TRANSPARENT)
    for ox, oy in open_gap_coords:
        for nx, ny in ((ox - 1, oy), (ox + 1, oy), (ox, oy - 1), (ox, oy + 1)):
            if (nx, ny) not in open_gap_coords and img.getpixel((nx, ny))[3] == 255:
                px(img, nx, ny, c("red", 0))

    # Front Red Wooden Wheel Rim
    for y in range(7, 22):
        for x in range(3, 29):
            if y > embed_line(x):
                continue
            d = math.hypot(x - cx, y - cy)
            if 8.7 <= d <= 12.2:
                if d >= 11.35 or d <= 9.35:
                    px(img, x, y, c("red", 0))
                else:
                    if x < 13 and y < 16:
                        col = c("red", 5) if d > 10.3 else c("red", 4)
                    elif x < 17 and y < 14:
                        col = c("red", 4)
                    elif x < 10:
                        col = c("red", 4) if d > 10.3 else c("red", 3)
                    elif x > 21 and y >= 15:
                        col = c("red", 2) if d > 10.2 else c("red", 1)
                    else:
                        col = c("red", 3)
                    px(img, x, y, col)

    # Subtle iron rivets on red rim
    for rx, ry in ((6, 15), (11, 9), (20, 9), (25, 15)):
        px(img, rx, ry, c("red", 5) if rx < 16 else c("red", 2))

    # Central 3/4 Red Hub projecting slightly forward above the ice line
    rect(img, 13, 16, 18, 20, c("red", 3))
    hline(img, 14, 17, 15, c("red", 0))
    hline(img, 14, 17, 16, c("red", 5))
    px(img, 13, 16, c("red", 0))
    px(img, 18, 16, c("red", 0))
    vline(img, 12, 17, 20, c("red", 0))
    vline(img, 19, 17, 20, c("red", 0))
    px(img, 13, 17, c("red", 4))
    px(img, 14, 17, c("red", 5))
    px(img, 18, 19, c("red", 1))
    px(img, 18, 20, c("red", 1))
    # Iron axle band inside hub
    rect(img, 14, 18, 17, 20, c("steel", 2))
    px(img, 14, 18, c("steel", 4))
    px(img, 15, 19, c("steel", 0))
    px(img, 16, 19, c("steel", 0))
    hline(img, 13, 18, 21, c("red", 0))

    # 4. Thick Snow Blanket along the Wheel's Upper Arc (3/4 top plane + front overhang)
    for x in range(6, 26):
        dx = x - cx
        if abs(dx) > 10.5:
            continue
        arc_top = round(cy_back - math.sqrt(max(0.0, 12.0 * 12.0 - dx * dx)))
        s_top = max(2, arc_top - 2)
        drip = 1 if x in (9, 14, 18, 22) else 0
        s_bot = arc_top + 1 + drip
        # Ensure red rim stays visible underneath snow at top center
        if 11 <= x <= 20:
            s_bot = min(s_bot, 7 + drip if x in (14, 18) else 7)

        px(img, x, s_top, c("coolwhite", 0))
        for y in range(s_top + 1, s_bot):
            if y == s_top + 1:
                col = c("white", 6) if x < 18 else c("coolwhite", 5)
            elif y == s_bot - 1:
                col = c("coolwhite", 3) if x < 17 else c("coolwhite", 2)
            else:
                col = c("coolwhite", 5) if x < 15 else c("coolwhite", 4)
            px(img, x, y, col)
        px(img, x, s_bot, c("coolwhite", 1) if x < 19 else c("coolwhite", 0))

    px(img, 5, 10, c("coolwhite", 0))
    px(img, 5, 11, c("coolwhite", 4))
    px(img, 5, 12, c("coolwhite", 0))
    px(img, 26, 10, c("coolwhite", 0))
    px(img, 26, 11, c("coolwhite", 3))
    px(img, 26, 12, c("coolwhite", 0))

    # 5. Crushed frost collar where the red wheel sinks into the blue ice
    for fx, fy, fcol in (
        (4, 20, c("glass", 6)), (5, 21, c("glass", 6)), (6, 21, c("glass", 5)),
        (7, 20, c("glass", 6)), (13, 21, c("glass", 6)), (14, 22, c("glass", 5)),
        (17, 22, c("glass", 5)), (18, 21, c("glass", 4)), (24, 20, c("glass", 5)),
        (25, 21, c("glass", 5)), (26, 21, c("glass", 4)), (27, 20, c("glass", 4)),
    ):
        px(img, fx, fy, fcol)

    return img


def draw_winter_parka_stand() -> Image.Image:
    img = Image.new("RGBA", (32, 48), TRANSPARENT)

    # 1. Opaque soft contact shadow under the two feet & coat hem
    rect(img, 6, 45, 13, 46, c("pavement", 0))
    rect(img, 7, 45, 12, 46, c("ink", 0))
    rect(img, 18, 45, 25, 46, c("pavement", 0))
    rect(img, 19, 45, 24, 46, c("ink", 0))
    rect(img, 12, 43, 19, 44, c("pavement", 0))
    hline(img, 13, 18, 44, c("asphalt", 0))

    # 2. Broad Wooden Stand: top finial, wide crossbar ends, recessed lower stretcher & two feet
    # Top finial peeking behind hood
    hline(img, 14, 17, 1, c("wood", 0))
    px(img, 13, 2, c("wood", 0))
    px(img, 14, 2, c("wood", 6))
    px(img, 15, 2, c("wood", 5))
    px(img, 16, 2, c("wood", 4))
    px(img, 17, 2, c("wood", 3))
    px(img, 18, 2, c("wood", 0))
    hline(img, 14, 17, 3, c("wood", 3))

    # Broad wooden crossbar protruding from both stubby outstretched sleeves (3/4 top + front planes)
    # Left crossbar tip (x=1..3, y=19..23)
    hline(img, 1, 3, 19, c("wood", 0))
    hline(img, 1, 3, 20, c("wood", 6))
    px(img, 1, 20, c("cedar", 5))
    hline(img, 1, 3, 21, c("wood", 4))
    hline(img, 1, 3, 22, c("wood", 3))
    hline(img, 1, 3, 23, c("wood", 0))
    vline(img, 0, 20, 22, c("wood", 0))

    # Right crossbar tip (x=28..30, y=19..23)
    hline(img, 28, 30, 19, c("wood", 0))
    hline(img, 28, 30, 20, c("wood", 5))
    hline(img, 28, 30, 21, c("wood", 3))
    hline(img, 28, 30, 22, c("wood", 2))
    hline(img, 28, 30, 23, c("wood", 0))
    vline(img, 31, 20, 22, c("wood", 0))

    # Recessed wooden stand cross-rail high under hem shadow
    hline(img, 13, 18, 38, c("wood", 1))
    hline(img, 13, 18, 39, c("wood", 0))

    # Two distinct 3/4 wooden/boot-shaped stand feet visible below the hem (left: x=7..13, right: x=18..24)
    # Left foot
    for y in range(38, 45):
        x0 = 9 if y <= 40 else (8 if y == 41 else 7)
        x1 = 13
        px(img, x0, y, c("wood", 0))
        px(img, x1, y, c("wood", 0))
        for x in range(x0 + 1, x1):
            if y <= 39:
                col = c("wood", 2)
            elif y == 40:
                col = c("wood", 4) if x <= 11 else c("wood", 3)
            elif y in (41, 42):
                # 3/4 top plane of left foot
                col = c("wood", 6) if x <= 10 else c("wood", 5)
            else:
                # Front toe/sole face
                col = c("wood", 4) if x <= 9 else c("wood", 3)
            px(img, x, y, col)
    px(img, 8, 41, c("wood", 0))
    px(img, 7, 42, c("wood", 0))
    hline(img, 7, 12, 45, c("wood", 0))

    # Right foot
    for y in range(38, 45):
        x0 = 18
        x1 = 22 if y <= 40 else (23 if y == 41 else 24)
        px(img, x0, y, c("wood", 0))
        px(img, x1, y, c("wood", 0))
        for x in range(x0 + 1, x1):
            if y <= 39:
                col = c("wood", 1)
            elif y == 40:
                col = c("wood", 3) if x <= 20 else c("wood", 2)
            elif y in (41, 42):
                # 3/4 top plane of right foot
                col = c("wood", 5) if x <= 21 else c("wood", 4)
            else:
                # Front toe/sole face
                col = c("wood", 3) if x <= 20 else c("wood", 2)
            px(img, x, y, col)
    px(img, 23, 41, c("wood", 0))
    px(img, 24, 42, c("wood", 0))
    hline(img, 19, 24, 45, c("wood", 0))

    # 3. Blue Winter Parka: shoulders, stubby outstretched sleeves & quilted body
    # Stubby outstretched sleeves (x=3..9 left, x=22..28 right, y=14..24)
    for y in range(14, 25):
        # Left sleeve
        if y == 14:
            hline(img, 7, 10, y, c("blue", 0))
        elif y == 15:
            px(img, 5, y, c("blue", 0))
            px(img, 6, y, c("blue", 0))
            hline(img, 7, 10, y, c("blue", 5))
        elif y == 16:
            px(img, 4, y, c("cream", 0))
            px(img, 5, y, c("blue", 0))
            hline(img, 6, 10, y, c("blue", 5))
        elif 17 <= y <= 23:
            # Cream fur cuff at x=3..4
            px(img, 3, y, c("cream", 0))
            cuff_col = c("cream", 6) if y <= 19 else (c("cream", 4) if y <= 21 else c("cream", 2))
            px(img, 4, y, cuff_col)
            # Puffy blue sleeve
            if y <= 18:
                s_col = c("blue", 5)
            elif y <= 20:
                s_col = c("blue", 4)
            elif y <= 22:
                s_col = c("blue", 3)
            else:
                s_col = c("blue", 2)
            hline(img, 5, 9, y, s_col)
            px(img, 5, y, c("blue", 4) if y <= 20 else c("blue", 2))
        elif y == 24:
            px(img, 4, y, c("cream", 0))
            hline(img, 5, 7, y, c("blue", 0))

        # Right sleeve
        if y == 14:
            hline(img, 21, 24, y, c("blue", 0))
        elif y == 15:
            hline(img, 21, 24, y, c("blue", 4))
            px(img, 25, y, c("blue", 0))
            px(img, 26, y, c("blue", 0))
        elif y == 16:
            hline(img, 21, 25, y, c("blue", 4))
            px(img, 26, y, c("blue", 0))
            px(img, 27, y, c("cream", 0))
        elif 17 <= y <= 23:
            if y <= 18:
                s_col = c("blue", 4)
            elif y <= 20:
                s_col = c("blue", 3)
            elif y <= 22:
                s_col = c("blue", 2)
            else:
                s_col = c("blue", 1)
            hline(img, 22, 26, y, s_col)
            cuff_col = c("cream", 5) if y <= 19 else (c("cream", 3) if y <= 21 else c("cream", 1))
            px(img, 27, y, cuff_col)
            px(img, 28, y, c("cream", 0))
        elif y == 24:
            hline(img, 24, 26, y, c("blue", 0))
            px(img, 27, y, c("cream", 0))

    # Main parka torso and gently flared winter skirt (y=13..38)
    for y in range(13, 39):
        if y <= 15:
            x0, x1 = 8, 23
        elif y <= 23:
            x0, x1 = 8, 23
        elif y <= 27:
            x0, x1 = 8, 23
        elif y <= 32:
            x0, x1 = 7, 24
        elif y <= 36:
            x0, x1 = 6, 25
        elif y == 37:
            x0, x1 = 7, 24
        else:
            x0, x1 = 9, 22

        if y == 38:
            hline(img, x0, x1, y, c("blue", 0))
            continue

        # Side outlines where torso borders transparent space
        if y >= 23:
            px(img, x0, y, c("blue", 0))
            px(img, x1, y, c("blue", 0))
            if y == 37:
                px(img, 6, 36, c("blue", 0))
                px(img, 25, 36, c("blue", 0))
                px(img, 7, 37, c("blue", 0))
                px(img, 8, 37, c("blue", 0))
                px(img, 23, 37, c("blue", 0))
                px(img, 24, 37, c("blue", 0))

        inner_0 = x0 + (1 if y >= 23 else 0)
        inner_1 = x1 - (1 if y >= 23 else 0)
        for x in range(inner_0, inner_1 + 1):
            # 3/4 top shoulder slope (y=13..18) vs front quilted coat (y=19..37)
            if y <= 18:
                col = c("blue", 5) if x < 16 else c("blue", 4)
            else:
                if x <= 10:
                    col = c("blue", 4)
                elif x <= 16:
                    col = c("blue", 3)
                elif x <= 21:
                    col = c("blue", 2)
                else:
                    col = c("blue", 1)
            px(img, x, y, col)

    # Shoulder top-edge outlines
    px(img, 8, 13, c("blue", 0))
    px(img, 23, 13, c("blue", 0))
    # Underarm fold creases separating sleeves from torso
    vline(img, 8, 20, 23, c("blue", 1))
    vline(img, 23, 20, 23, c("navy", 0))

    # Horizontal quilted parka baffles + highlights
    for by in (22, 27, 32):
        for x in range(8 if by < 32 else 7, 23 if by < 32 else 24):
            px(img, x, by, c("blue", 1) if x < 18 else c("navy", 1))
            px(img, x, by + 1, c("blue", 5) if x < 13 else (c("blue", 4) if x < 19 else c("blue", 3)))

    # Bottom hem puff highlight & shadow roll
    hline(img, 9, 16, 36, c("blue", 4))
    hline(img, 17, 22, 36, c("blue", 2))
    hline(img, 9, 22, 37, c("blue", 1))

    # Two angled front pocket flaps
    hline(img, 8, 11, 29, c("blue", 5))
    hline(img, 8, 11, 30, c("blue", 1))
    hline(img, 20, 23, 29, c("blue", 3))
    hline(img, 20, 23, 30, c("navy", 1))

    # Center vertical storm-flap placket with 3 wooden/cream toggles
    for y in range(16, 37):
        px(img, 14, y, c("blue", 4))
        px(img, 15, y, c("blue", 3))
        px(img, 16, y, c("blue", 3))
        px(img, 17, y, c("blue", 1))
    for ty in (20, 26, 31):
        px(img, 14, ty, c("wood", 2))
        px(img, 15, ty, c("cream", 5))
        px(img, 16, ty, c("cedar", 5))

    # 4. 3/4 Blue Hood Crown + Deep Plush Cream Fur Hood Ruff
    # Outer blue hood crown (top plane clearly visible above the fur trim)
    for y in range(3, 9):
        hx0 = 11 if y == 3 else (10 if y == 4 else 9)
        hx1 = 20 if y == 3 else (21 if y == 4 else 22)
        if y == 3:
            hline(img, hx0, hx1, y, c("blue", 0))
        else:
            px(img, hx0, y, c("blue", 0))
            px(img, hx1, y, c("blue", 0))
            for x in range(hx0 + 1, hx1):
                if x < 15:
                    col = c("blue", 5) if y <= 6 else c("blue", 4)
                elif x == 15:
                    col = c("blue", 3)
                else:
                    col = c("blue", 4) if y <= 5 else c("blue", 3)
                px(img, x, y, col)
    px(img, 10, 3, c("blue", 0))
    px(img, 21, 3, c("blue", 0))

    # Plush Cream Fur Ruff wrapping around the deep hood cavity (x=8..23, y=6..16)
    for y in range(6, 17):
        if y == 6:
            fx0, fx1 = 10, 21
        elif y == 7:
            fx0, fx1 = 9, 22
        elif 8 <= y <= 13:
            fx0, fx1 = 8, 23
        elif y == 14:
            fx0, fx1 = 9, 22
        elif y == 15:
            fx0, fx1 = 11, 20
        else:
            fx0, fx1 = 13, 18

        for x in range(fx0, fx1 + 1):
            is_border = (
                x == fx0
                or x == fx1
                or (y == 6 and 10 <= x <= 21)
                or (y == 16 and 13 <= x <= 18)
                or (y == 15 and x in (11, 12, 19, 20))
                or (y == 14 and x in (9, 10, 21, 22))
            )
            if is_border:
                px(img, x, y, c("cream", 0))
            else:
                if x < 14 and y < 12:
                    col = c("cream", 6) if (x + y) % 2 == 0 else c("cream", 5)
                elif x < 17 and y < 10:
                    col = c("cream", 5)
                elif x >= 19 and y >= 11:
                    col = c("cream", 3) if (x + y) % 2 == 0 else c("cream", 2)
                else:
                    col = c("cream", 4) if x < 18 else c("cream", 3)
                px(img, x, y, col)

    # Shaded inner fur lip framing the deep hood opening
    hline(img, 11, 20, 8, c("cream", 2))
    vline(img, 11, 9, 13, c("cream", 3))
    vline(img, 20, 9, 13, c("cream", 1))
    hline(img, 12, 19, 13, c("cream", 3))
    px(img, 15, 14, c("cream", 2))
    px(img, 16, 15, c("cream", 2))

    # Deep dark hood cavity (x=12..19, y=9..12) with wooden stand top post glimpsed inside
    for y in range(9, 13):
        for x in range(12, 20):
            col = c("navy", 0) if y <= 10 or x >= 17 else c("navy", 1)
            px(img, x, y, col)
    # Glimpse of wooden stand hanger neck inside the deep hood
    hline(img, 14, 17, 11, c("wood", 4))
    px(img, 17, 11, c("wood", 2))
    hline(img, 13, 18, 12, c("wood", 3))
    px(img, 18, 12, c("wood", 1))

    return img


def draw_winter_lantern_sledge() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Opaque soft contact shadow beneath sled runners
    hline(img, 3, 28, 30, c("pavement", 0))
    hline(img, 5, 26, 30, c("ink", 0))
    hline(img, 6, 20, 27, c("pavement", 0))
    hline(img, 21, 26, 20, c("pavement", 0))

    # 2. Far Red Runner & Far Curled Tip projecting right past the lantern glass (y=13..19, x=21..28)
    # Small back tail of far runner peeking at left
    px(img, 1, 19, c("red", 0))
    px(img, 2, 18, c("red", 0))
    px(img, 2, 19, c("red", 2))
    px(img, 1, 20, c("red", 0))
    px(img, 2, 20, c("red", 0))

    # Far runner emerging past the glass (x=21..28, y=13..19) with open curl eye at (25..26, 15..16)
    far_curl_outline = [
        (22, 19), (23, 19), (24, 19), (25, 19), (26, 19),
        (27, 18), (28, 17), (28, 16), (28, 15), (28, 14),
        (27, 13), (26, 13), (25, 13), (24, 13),
        (23, 14), (23, 15), (24, 16),
        (24, 17), (25, 17), (26, 17),
        (26, 15), (25, 15),
    ]
    for ox, oy in far_curl_outline:
        px(img, ox, oy, c("red", 0))

    far_curl_body = [
        (22, 18, 2), (23, 18, 3), (24, 18, 3), (25, 18, 3), (26, 18, 2),
        (27, 17, 3), (27, 16, 3), (27, 15, 4), (27, 14, 4),
        (26, 14, 4), (25, 14, 4), (24, 14, 3), (24, 15, 2),
    ]
    for bx, by, shade in far_curl_body:
        px(img, bx, by, c("red", shade))
    # Guarantee open transparent eye inside far runner curl
    px(img, 25, 16, TRANSPARENT)
    px(img, 26, 16, TRANSPARENT)

    # 3. Red Sled 3/4 Top Slatted Deck & Front Apron (x=2..23, y=16..25)
    hline(img, 3, 22, 16, c("red", 0))
    for y in range(17, 24):
        px(img, 2, y, c("red", 0))
        px(img, 23, y, c("red", 0))
        for x in range(3, 23):
            if y == 23:
                # Bright front edge of 3/4 top deck plane
                col = c("red", 5) if x < 15 else c("red", 4)
            elif y in (19, 21):
                # Horizontal slat plank grooves
                col = c("red", 2) if x >= 18 else c("red", 3)
            else:
                col = c("red", 4) if x < 16 else c("red", 3)
            px(img, x, y, col)

    # Front vertical apron rail of sled deck (y=24..25)
    px(img, 2, 24, c("red", 0))
    hline(img, 3, 14, 24, c("red", 3))
    hline(img, 15, 22, 24, c("red", 2))
    px(img, 23, 24, c("red", 0))
    hline(img, 3, 22, 25, c("red", 0))

    # Three vertical sled stanchions + front diagonal strut linking deck to near runner
    for sx in (5, 12, 19):
        vline(img, sx - 1, 26, 27, c("red", 0))
        vline(img, sx, 25, 27, c("red", 3))
        vline(img, sx + 1, 25, 27, c("red", 1))
        vline(img, sx + 2, 26, 27, c("red", 0))

    # Diagonal nose brace at right end of sled bed
    px(img, 22, 25, c("red", 3))
    px(img, 23, 25, c("red", 0))
    px(img, 23, 26, c("red", 3))
    px(img, 24, 26, c("red", 0))
    px(img, 24, 27, c("red", 3))
    px(img, 25, 27, c("red", 0))

    # 4. Near Red Runner & Foreground Curled Tip projecting past the glass (x=2..30, y=20..29)
    # Runner blade horizontal section
    px(img, 2, 27, c("red", 0))
    px(img, 2, 28, c("red", 4))
    px(img, 1, 28, c("red", 0))
    px(img, 2, 29, c("red", 0))
    hline(img, 3, 26, 27, c("red", 0))
    # Restore stanchion joints through y=27
    for sx in (5, 12, 19):
        px(img, sx, 27, c("red", 3))
        px(img, sx + 1, 27, c("red", 2))
    hline(img, 3, 17, 28, c("red", 4))
    hline(img, 18, 27, 28, c("red", 3))
    hline(img, 3, 27, 29, c("red", 0))

    # Foreground runner curl projecting past the glass (x=25..30, y=20..29)
    near_curl_outline = [
        (28, 29), (29, 28), (30, 27), (30, 26), (30, 25), (30, 24), (30, 23), (30, 22),
        (29, 21), (28, 20), (27, 20), (26, 20),
        (25, 21), (25, 22), (25, 23), (26, 24),
        (27, 22), (28, 22), (28, 25), (27, 26), (26, 26), (26, 27),
    ]
    for ox, oy in near_curl_outline:
        px(img, ox, oy, c("red", 0))

    near_curl_body = [
        (27, 28, 3), (28, 28, 3), (28, 27, 4), (29, 27, 3),
        (29, 26, 4), (29, 25, 4), (29, 24, 5), (29, 23, 5), (29, 22, 5),
        (28, 21, 5), (27, 21, 5), (26, 21, 5),
        (26, 22, 4), (26, 23, 3),
    ]
    for bx, by, shade in near_curl_body:
        px(img, bx, by, c("red", shade))
    # Guarantee open transparent eye inside foreground runner curl
    for ex, ey in ((27, 23), (28, 23), (27, 24), (28, 24), (27, 25)):
        px(img, ex, ey, TRANSPARENT)

    # 5. Squat Amber Lantern filling the red sled bed (x=5..20, y=1..22)
    # Cast shadow of lantern onto the red sled planks
    hline(img, 7, 20, 22, c("red", 1))
    px(img, 20, 20, c("red", 1))
    px(img, 20, 21, c("red", 1))

    # Squat black metal lantern base collar (curved 3/4 cylinder footprint)
    for y in range(19, 23):
        bx0, bx1 = (7, 18) if y == 22 else (6, 19)
        if y == 22:
            hline(img, bx0, bx1, y, c("kuro", 0))
        else:
            px(img, bx0, y, c("kuro", 0))
            px(img, bx1, y, c("kuro", 0))
            if y == 21:
                px(img, 6, 21, c("kuro", 0))
                px(img, 19, 21, c("kuro", 0))
            for x in range(bx0 + 1, bx1):
                col = c("kuro", 4) if x <= 9 else (c("kuro", 2) if x <= 14 else c("kuro", 1))
                px(img, x, y, col)

    # Squat glowing amber glass chamber (x=6..19, y=12..20 — 14px wide x 9px tall)
    flame_cx, flame_cy = 12.2, 16.2
    for y in range(12, 21):
        gx0, gx1 = (7, 18) if y == 20 else (6, 19)
        px(img, gx0, y, c("orange", 0))
        px(img, gx1, y, c("orange", 0))
        for x in range(gx0 + 1, gx1):
            d = math.hypot((x - flame_cx) * 0.85, (y - flame_cy) * 1.15)
            if d < 1.8:
                col = c("yellow", 5)
            elif d < 3.1:
                col = c("yellow", 4)
            elif d < 4.4:
                col = c("orange", 4)
            elif d < 5.8:
                col = c("orange", 3)
            else:
                col = c("orange", 2) if x >= 15 or y >= 19 else c("orange", 3)
            px(img, x, y, col)

    # Top-left curved glass specular reflection & warm backlit vertical guard wires
    px(img, 8, 13, c("yellow", 5))
    px(img, 8, 14, c("yellow", 5))
    px(img, 9, 13, c("orange", 5))
    for wy in range(13, 20):
        px(img, 9, wy, c("orange", 2) if 15 <= wy <= 17 else c("orange", 1))
        px(img, 16, wy, c("orange", 1) if 15 <= wy <= 17 else c("orange", 0))
    hline(img, 8, 17, 20, c("orange", 1))

    # Wide 3/4 Top Cap / Hood of the lantern (x=5..20, y=7..12 — 6px tall visible top plane!)
    cap_bounds = {
        7: (8, 17),
        8: (6, 19),
        9: (5, 20),
        10: (5, 20),
        11: (5, 20),
        12: (7, 18),
    }
    for y, (cx0, cx1) in cap_bounds.items():
        if y in (7, 12):
            hline(img, cx0, cx1, y, c("kuro", 0))
        else:
            px(img, cx0, y, c("kuro", 0))
            px(img, cx1, y, c("kuro", 0))
            for x in range(cx0 + 1, cx1):
                if y == 8:
                    col = c("kuro", 5) if x <= 12 else (c("kuro", 4) if x <= 16 else c("kuro", 3))
                elif y == 9:
                    col = c("kuro", 5) if 8 <= x <= 11 else (c("kuro", 4) if x <= 15 else c("kuro", 2))
                elif y == 10:
                    col = c("kuro", 4) if x <= 10 else (c("kuro", 3) if x <= 15 else c("kuro", 2))
                else:
                    # Overhanging front cap brim
                    col = c("kuro", 2) if x <= 13 else c("kuro", 1)
                px(img, x, y, col)
    px(img, 6, 11, c("kuro", 0))
    px(img, 19, 11, c("kuro", 0))
    # Specular glint on top-left of cap dome
    px(img, 9, 8, c("kuro", 6))
    px(img, 10, 8, c("kuro", 6))

    # Raised central vent boss where handle mounts (x=10..15, y=7..8)
    hline(img, 10, 15, 7, c("kuro", 3))
    px(img, 11, 7, c("kuro", 5))
    px(img, 12, 7, c("kuro", 4))
    px(img, 9, 7, c("kuro", 0))
    px(img, 16, 7, c("kuro", 0))

    # Black loop handle rising cleanly above the cap (x=9..16, y=1..7) with open transparent loop hole
    hline(img, 11, 14, 1, c("kuro", 0))
    px(img, 10, 2, c("kuro", 0))
    px(img, 11, 2, c("kuro", 5))
    px(img, 12, 2, c("kuro", 4))
    px(img, 13, 2, c("kuro", 4))
    px(img, 14, 2, c("kuro", 3))
    px(img, 15, 2, c("kuro", 0))

    px(img, 9, 3, c("kuro", 0))
    px(img, 10, 3, c("kuro", 4))
    hline(img, 11, 14, 3, c("kuro", 0))
    px(img, 15, 3, c("kuro", 2))
    px(img, 16, 3, c("kuro", 0))

    for hy in range(4, 7):
        px(img, 9, hy, c("kuro", 0))
        px(img, 10, hy, c("kuro", 3) if hy < 6 else c("kuro", 2))
        # Open loop center (x=11..14, y=4..6)
        for hx in range(11, 15):
            px(img, hx, hy, TRANSPARENT)
        px(img, 15, hy, c("kuro", 2) if hy == 4 else c("kuro", 1))
        px(img, 16, hy, c("kuro", 0))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB ({r}, {g}, {b}) at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Ensure ImageDraw is referenced cleanly per contract imports
    _ = ImageDraw

    sprites = [
        ("fa-ice-laced-wagon-wheel", (32, 32), draw_ice_laced_wagon_wheel()),
        ("fa-winter-parka-stand", (32, 48), draw_winter_parka_stand()),
        ("fa-winter-lantern-sledge", (32, 32), draw_winter_lantern_sledge()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()