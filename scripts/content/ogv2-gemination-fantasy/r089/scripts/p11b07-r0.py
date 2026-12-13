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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for shades in PAL.values() for rgb in shades}


def px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img: Image.Image, x1: int, x2: int, y: int, rgb: tuple[int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, rgb)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgb: tuple[int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, rgb)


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


def draw_snowbound_butterfly_chair() -> Image.Image:
    """32x32 3/4 top-down side-angled folding butterfly chair:
    black metal X-frame + orange canvas sling seat, half buried in snow."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    O = PAL["orange"]
    K = PAL["kuro"]
    S = PAL["steel"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    T = PAL["tile"]

    # 1. Snowbank geometry (3/4 top plane y=17..25, front face y=24..29, contact shadow y=29..30)
    snow_top = {
        1: 21, 2: 19, 3: 18, 4: 17, 5: 17, 6: 17, 7: 18, 8: 18, 9: 19,
        10: 19, 11: 19, 12: 19, 13: 20, 14: 20, 15: 20, 16: 20, 17: 20,
        18: 19, 19: 19, 20: 19, 21: 19, 22: 18, 23: 18, 24: 17, 25: 17,
        26: 18, 27: 18, 28: 19, 29: 20, 30: 22,
    }
    snow_ridge = {
        1: 23, 2: 24, 3: 24, 4: 24, 5: 24, 6: 24, 7: 25, 8: 25, 9: 25,
        10: 25, 11: 25, 12: 25, 13: 25, 14: 25, 15: 25, 16: 25, 17: 25,
        18: 25, 19: 25, 20: 24, 21: 24, 22: 24, 23: 24, 24: 24, 25: 24,
        26: 24, 27: 24, 28: 24, 29: 23, 30: 23,
    }
    snow_bot = {
        1: 25, 2: 27, 3: 28, 4: 28, 5: 28, 6: 28, 7: 28, 8: 29, 9: 29,
        10: 29, 11: 29, 12: 29, 13: 29, 14: 29, 15: 29, 16: 29, 17: 29,
        18: 29, 19: 29, 20: 29, 21: 29, 22: 29, 23: 28, 24: 28, 25: 28,
        26: 28, 27: 27, 28: 27, 29: 26, 30: 24,
    }

    for x in range(1, 31):
        yt = snow_top[x]
        yr = snow_ridge[x]
        yb = snow_bot[x]

        # Back snow crest outline
        px(img, x, yt, CW[1] if (x <= 5 or x >= 25) else CW[2])

        # Snow top plane (lit from top-left)
        for y in range(yt + 1, yr + 1):
            if x <= 9 and y <= 22:
                col = W[6]
            elif 23 <= x <= 27 and y <= 20:
                col = W[6]
            elif x >= 24 and y >= 22:
                col = CW[4]
            elif y == yr:
                col = CW[4] if x >= 18 else CW[5]
            else:
                col = W[5] if (x + y) % 3 != 0 else CW[5]
            px(img, x, y, col)

        # Snow front vertical/drifted face
        for y in range(yr + 1, yb):
            if y == yr + 1:
                col = CW[3] if x < 21 else CW[2]
            else:
                col = CW[2] if x < 13 else CW[1]
            px(img, x, y, col)

        # Snow outer/bottom outline
        px(img, x, yb, CW[0])

    # Close left and right edges of snowbank
    vline(img, 1, snow_top[1], snow_bot[1], CW[0])
    vline(img, 30, snow_top[30], snow_bot[30], CW[0])

    # Cast shadow of chair onto snow top plane
    for x in range(9, 22):
        for y in range(20, 24):
            if y <= snow_ridge[x]:
                if 11 <= x <= 19 and 20 <= y <= 22:
                    px(img, x, y, CW[1])
                else:
                    px(img, x, y, CW[2])

    # Opaque ground contact shadow under snowbank
    for x in range(4, 28):
        yb = snow_bot[x]
        px(img, x, yb + 1, T[1] if 8 <= x <= 22 else CW[0])

    # 2. Far-side black metal frame struts (behind the orange sling, plunging into snow)
    # Left-back support rod
    for x, y in bresenham(6, 9, 5, 19):
        px(img, x - 1, y, K[0])
        px(img, x, y, K[2])
        if 12 <= y <= 17:
            px(img, x - 1, y, K[3])
            px(img, x - 2, y, K[0])
    px(img, 4, 19, CW[1])
    px(img, 5, 19, CW[1])

    # Far-right diagonal strut from P_BR (26, 9) down-left into snow at (22, 21)
    for x, y in bresenham(26, 10, 22, 21):
        px(img, x, y, K[2])
        px(img, x + 1, y, K[0])
        px(img, x - 1, y, K[3] if y < 18 else K[1])

    # 3. Orange canvas butterfly chair sling (side-angled 3/4 view facing right)
    # Tall backrest on left (P_BL=(10,2), P_FL=(4,7)), sagging middle bowl, lower front edge on right (P_BR=(26,9), P_FR=(21,14))
    y_top = {
        4: 7, 5: 6, 6: 6, 7: 5, 8: 4, 9: 3, 10: 2,
        11: 3, 12: 4, 13: 6, 14: 7, 15: 8, 16: 8, 17: 9, 18: 9,
        19: 10, 20: 10, 21: 10, 22: 10, 23: 10, 24: 9, 25: 9, 26: 9,
    }
    y_rim = {
        4: 7, 5: 8, 6: 10, 7: 11, 8: 12, 9: 13, 10: 14,
        11: 15, 12: 15, 13: 16, 14: 16, 15: 16, 16: 16, 17: 16,
        18: 15, 19: 15, 20: 14, 21: 14, 22: 14, 23: 13, 24: 12, 25: 11, 26: 10,
    }
    y_bot = {
        4: 9, 5: 11, 6: 13, 7: 14, 8: 16, 9: 17, 10: 18,
        11: 18, 12: 19, 13: 19, 14: 19, 15: 19, 16: 19, 17: 19,
        18: 18, 19: 18, 20: 17, 21: 16, 22: 15, 23: 14, 24: 13, 25: 12, 26: 10,
    }

    for x in range(4, 27):
        yt = y_top[x]
        yr = y_rim[x]
        yb = y_bot[x]

        # Concave top/interior plane of the orange sling
        for y in range(yt + 1, yr):
            if y == yt + 1 and (6 <= x <= 13 or 23 <= x <= 25):
                col = O[5] if 7 <= x <= 11 else O[4]
            elif x <= 12 and y <= yt + 5:
                col = O[4]
            elif 12 <= x <= 19 and y >= yr - 3:
                col = O[1] if (13 <= x <= 17 and y >= yr - 2) else O[2]
            else:
                col = O[3]
            px(img, x, y, col)

        # Near rim highlight separating interior hollow from hanging outer side
        if yr > yt:
            if x <= 11:
                px(img, x, yr, O[5])
            elif x <= 20:
                px(img, x, yr, O[4])
            else:
                px(img, x, yr, O[3])

        # Outer hanging belly & right-front apron of the sling
        for y in range(yr + 1, yb):
            if x >= 21:
                col = O[1]
            elif y == yr + 1 and x <= 17:
                col = O[2]
            else:
                col = O[1]
            px(img, x, y, col)

        # Top and bottom dark orange outlines
        px(img, x, yt, O[0])
        px(img, x, yb, O[0])

    # Ensure continuous 1px dark orange outline along steep vertical steps
    vline(img, 4, 7, 9, O[0])
    px(img, 13, 5, O[0])
    px(img, 5, 10, O[0])
    px(img, 6, 12, O[0])
    px(img, 8, 15, O[0])
    vline(img, 26, 9, 10, O[0])

    # Fabric tension crease lines inside the concave sling seat
    for cx, cy in [(9, 7), (10, 9), (11, 11), (12, 12)]:
        px(img, cx, cy, O[3])
    for cx, cy in [(22, 11), (20, 12), (18, 13)]:
        px(img, cx, cy, O[2])

    # 4. Near-side Black Metal X-Frame crossing in front of lower sling and plunging into snow
    # Bar 2 (drawn first so Bar 1 crosses cleanly with central pivot pin):
    # from near-right seat corner (21, 15) diagonally down-left into snow at (7, 23)
    bar2_pts = bresenham(21, 15, 7, 23)
    for cx, cy in bar2_pts:
        px(img, cx, cy - 1, K[3] if cx < 18 else K[2])
        px(img, cx, cy, K[1])
        px(img, cx, cy + 1, K[0])
        if cx <= 13:
            px(img, cx, cy - 2, K[0])

    # Bar 1: from near-left high backrest corner (4, 8) diagonally down-right into snow at (19, 23)
    bar1_pts = bresenham(4, 8, 19, 23)
    for cx, cy in bar1_pts:
        px(img, cx + 1, cy - 1, K[0])
        px(img, cx, cy, K[4] if cx <= 13 else K[3])
        px(img, cx - 1, cy, K[2])
        px(img, cx - 1, cy + 1, K[0])
        px(img, cx, cy + 1, K[0])

    # Bright steel pivot rivet at X-frame intersection (14, 18)
    px(img, 14, 18, S[5])
    px(img, 13, 18, K[2])
    px(img, 15, 18, K[1])
    px(img, 14, 19, K[0])

    # 4 Reinforced black metal/canvas corner pockets hooking onto frame tips
    # P_BL (10, 2)
    px(img, 10, 2, K[0])
    px(img, 9, 3, K[3])
    px(img, 10, 3, K[2])
    px(img, 11, 3, K[0])
    # P_FL (4, 7)
    px(img, 4, 7, K[0])
    px(img, 5, 7, K[3])
    px(img, 3, 8, K[0])
    px(img, 4, 8, K[4])
    px(img, 5, 8, K[1])
    # P_BR (26, 9)
    px(img, 26, 8, K[0])
    px(img, 25, 9, K[3])
    px(img, 26, 9, K[2])
    px(img, 27, 9, K[0])
    # P_FR (21, 14)
    px(img, 21, 14, K[4])
    px(img, 22, 14, K[0])
    px(img, 20, 15, K[2])
    px(img, 21, 15, K[1])

    # 5. Foreground snow tufts overlapping the buried ends of the metal X-frame legs
    # Left X-leg entry around (7, 23)
    px(img, 6, 22, CW[1])
    px(img, 9, 23, CW[1])
    hline(img, 6, 8, 23, W[6])
    hline(img, 5, 9, 24, W[5])

    # Right X-leg entry around (19, 23)
    px(img, 20, 22, CW[1])
    hline(img, 18, 20, 23, W[5])
    hline(img, 17, 21, 24, CW[5])

    # Far-right leg entry around (22, 21)
    px(img, 23, 20, CW[1])
    hline(img, 21, 23, 21, W[5])
    hline(img, 21, 24, 22, CW[4])

    return img


def draw_icebound_pumpkin_vine() -> Image.Image:
    """32x16 3/4 top-down orange ribbed pumpkin on a green vine with a leaf,
    encased in a clear pale-blue block of ice sitting on snow."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    O = PAL["orange"]
    F = PAL["foliage"]
    G = PAL["glass"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    T = PAL["tile"]

    # 1. Snow bed cushioning the ice block (x=1..30, y=11..15)
    # Left snow drift
    hline(img, 2, 4, 11, CW[1])
    vline(img, 1, 12, 13, CW[0])
    hline(img, 2, 5, 12, W[6])
    hline(img, 2, 6, 13, W[5])

    # Right snow drift
    hline(img, 27, 29, 11, CW[1])
    vline(img, 30, 12, 13, CW[0])
    hline(img, 27, 29, 12, W[5])
    hline(img, 26, 29, 13, CW[3])

    # Full-width snow base under the ice slab
    hline(img, 7, 13, 13, CW[3])
    hline(img, 14, 17, 13, W[5])
    hline(img, 18, 25, 13, CW[2])

    px(img, 2, 14, CW[0])
    hline(img, 3, 10, 14, CW[2])
    hline(img, 11, 26, 14, CW[1])
    hline(img, 27, 29, 14, CW[0])

    # Bottom snow outline & ground contact shadow (y=15)
    hline(img, 3, 7, 15, CW[0])
    hline(img, 8, 24, 15, T[1])
    hline(img, 25, 27, 15, CW[0])

    # 2. 3/4 Clear Pale-Blue Block of Ice (top plane y=1..6, front face y=7..12, x=3..28)
    # Back-top edge (y=1)
    hline(img, 5, 25, 1, G[2])
    px(img, 26, 1, G[1])

    # Top plane fill (y=2..5)
    px(img, 4, 2, G[2])
    hline(img, 5, 8, 2, W[6])
    hline(img, 9, 23, 2, G[6])
    hline(img, 24, 26, 2, G[5])
    px(img, 27, 2, G[1])

    for y in range(3, 6):
        px(img, 3, y, G[2])
        px(img, 4, y, W[6] if y <= 4 else G[6])
        hline(img, 5, 19, y, G[6])
        hline(img, 20, 26, y, G[5])
        px(img, 27, y, G[4])
        px(img, 28, y, G[1])

    # Front-top horizontal bevel ridge (y=6)
    px(img, 3, 6, G[2])
    hline(img, 4, 25, 6, W[6])
    px(img, 26, 6, G[6])
    px(img, 27, 6, G[4])
    px(img, 28, 6, G[1])

    # Front vertical face of ice slab (y=7..11)
    for y in range(7, 11):
        px(img, 3, y, G[2])
        px(img, 4, y, G[6] if y <= 9 else G[5])
        if y <= 8:
            hline(img, 5, 19, y, G[5])
            hline(img, 20, 25, y, G[4])
        else:
            hline(img, 5, 21, y, G[4])
            hline(img, 22, 25, y, G[3])
        px(img, 26, y, G[4] if y <= 8 else G[3])
        px(img, 27, y, G[3])
        px(img, 28, y, G[1])

    # Lower front face & bottom edge of ice block (y=11..12)
    px(img, 4, 11, G[2])
    hline(img, 5, 26, 11, G[3])
    hline(img, 7, 14, 11, G[5])
    px(img, 27, 11, G[2])
    px(img, 28, 11, G[1])

    hline(img, 5, 13, 12, G[2])
    hline(img, 18, 26, 12, G[1])

    # 3. Plump Orange 3-Ribbed Pumpkin inside the left-center of the ice block (x=6..16, y=2..10)
    pumpkin_rows = {
        2: (8, [O[0], O[4], O[4], F[0], F[4], O[3], O[0]]),
        3: (7, [O[0], O[5], O[4], O[2], F[1], F[3], O[2], O[3], O[0]]),
        4: (6, [O[0], O[4], O[5], O[2], O[5], O[4], O[4], O[2], O[3], O[2], O[0]]),
        5: (6, [O[0], O[4], O[5], O[2], O[5], O[4], O[3], O[2], O[3], O[2], O[0]]),
        6: (6, [O[0], O[4], O[4], O[2], O[4], O[4], O[3], O[2], O[3], O[1], O[0]]),
        7: (6, [O[0], O[3], O[4], O[2], O[4], O[3], O[3], O[1], O[2], O[1], O[0]]),
        8: (6, [O[0], O[3], O[3], O[1], O[3], O[3], O[2], O[1], O[2], O[1], O[0]]),
        9: (7, [O[0], O[2], O[1], O[2], O[2], O[1], O[1], O[1], O[0]]),
        10: (8, [O[0], O[0], O[1], O[1], O[0], O[0], O[0]]),
    }
    for y, (x_start, cols) in pumpkin_rows.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    # 4. Thick Green Stem breaking through top & curling into Green Vine + Pumpkin Leaf
    # Stem breaking through top of ice at x=11..15, y=0..2
    px(img, 12, 0, F[0])
    px(img, 13, 0, F[5])
    px(img, 14, 0, F[3])
    px(img, 15, 0, F[0])

    px(img, 11, 1, F[0])
    px(img, 12, 1, F[6])
    px(img, 13, 1, F[4])
    px(img, 14, 1, F[3])
    px(img, 15, 1, F[0])

    # White frost rim around stem breakthrough on ice top surface
    px(img, 10, 1, W[6])
    px(img, 10, 2, W[6])
    px(img, 16, 1, W[6])

    # Curling green vine sweeping into right half of ice block with tendril curl
    px(img, 14, 2, F[4])
    px(img, 15, 2, F[0])
    px(img, 15, 3, F[5])
    px(img, 16, 3, F[4])
    px(img, 17, 3, F[0])
    px(img, 16, 4, F[1])
    px(img, 17, 4, F[5])
    px(img, 18, 4, F[4])
    px(img, 19, 4, F[3])
    # Vine continuing right of leaf base into tendril spiral
    px(img, 23, 4, F[4])
    px(img, 24, 4, F[5])
    px(img, 25, 4, F[2])
    px(img, 24, 3, F[4])
    px(img, 25, 3, F[1])
    px(img, 25, 5, F[1])

    # Broad green pumpkin leaf (x=18..24, y=5..10)
    leaf_rows = {
        5: (19, [F[0], F[6], F[5], F[4], F[0]]),
        6: (18, [F[0], F[6], F[5], F[3], F[5], F[3], F[0]]),
        7: (18, [F[0], F[5], F[5], F[4], F[2], F[3], F[0]]),
        8: (18, [F[0], F[4], F[4], F[3], F[2], F[2], F[0]]),
        9: (19, [F[0], F[3], F[3], F[2], F[0]]),
        10: (21, [F[0], F[1], F[0]]),
    }
    for y, (x_start, cols) in leaf_rows.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    # 5. Crisp Clear-Ice Encasement Refraction & Specular Highlights
    # Front-top horizontal bevel ridge crossing over the outer 1px outlines at y=6
    px(img, 4, 6, W[6])
    px(img, 5, 6, W[6])
    px(img, 6, 6, G[6])
    px(img, 8, 6, W[6])
    px(img, 16, 6, G[5])
    px(img, 17, 6, W[6])
    px(img, 18, 6, G[6])
    px(img, 24, 6, G[6])
    px(img, 25, 6, W[6])

    # Diagonal glass shine on front blue ice face between pumpkin and leaf, plus right frost glint
    px(img, 17, 8, W[6])
    px(img, 16, 9, G[6])
    px(img, 15, 10, G[6])
    px(img, 25, 8, G[6])
    px(img, 24, 9, G[5])

    # Small foreground snow tuft overlapping bottom-center edge of ice block
    hline(img, 14, 16, 12, W[6])
    px(img, 17, 12, W[5])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-butterfly-chair", (32, 32), draw_snowbound_butterfly_chair()),
        ("fa-icebound-pumpkin-vine", (32, 16), draw_icebound_pumpkin_vine()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()