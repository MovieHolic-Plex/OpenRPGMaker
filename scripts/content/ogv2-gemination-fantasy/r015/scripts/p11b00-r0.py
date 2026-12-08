import math
import os
import random
import sys
from pathlib import Path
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


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def put(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def put_many(img: Image.Image, coords: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        put(img, x, y, c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, c)


def vline(img: Image.Image, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, c)


def bresenham(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_violet_geode() -> Image.Image:
    """32x32 split charcoal boulder lying open in two tilted halves lined with spiky violet crystals."""
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under both split halves
    hline(img, 4, 13, 27, col("asphalt", 0))
    hline(img, 5, 12, 28, col("asphalt", 0))
    hline(img, 6, 11, 27, col("kuro", 0))

    hline(img, 18, 28, 28, col("asphalt", 0))
    hline(img, 19, 27, 29, col("asphalt", 0))
    hline(img, 20, 26, 28, col("kuro", 0))

    # 2. LEFT HALF OF SPLIT BOULDER (x: 1..15, y: 4..27)
    l_rock = [
        (5, 4), (11, 4), (14, 7), (15, 12), (15, 21),
        (13, 26), (7, 27), (3, 25), (1, 20), (1, 11), (3, 6),
    ]
    d.polygon(l_rock, fill=col("ibushi", 2))

    # Chiseled rock facets on Left Half (top-left lit shoulder + deep 3/4 rocky front cliff y:19..26)
    d.polygon([(3, 6), (5, 4), (8, 4), (4, 10), (2, 18), (1, 16), (1, 11)], fill=col("ibushi", 4))
    put_many(img, [(4, 5), (5, 5), (3, 7), (2, 9), (2, 10), (2, 11)], col("ibushi", 5))

    # Front rock face facets (left lit, right shaded, craggy ledges)
    d.polygon([(2, 18), (6, 20), (7, 26), (3, 25), (1, 20)], fill=col("ibushi", 3))
    d.polygon([(7, 20), (14, 18), (15, 21), (13, 26), (7, 27)], fill=col("ibushi", 1))
    hline(img, 3, 6, 21, col("ibushi", 4))
    hline(img, 4, 8, 22, col("ibushi", 2))
    hline(img, 8, 12, 23, col("ibushi", 2))
    put_many(img, [(6, 23), (7, 24), (7, 25), (11, 21), (12, 22), (10, 25)], col("kuro", 1))

    # Outer rock outline (dark charcoal ramp, lighter on top-left, darkest on bottom/seam)
    for i in range(len(l_rock)):
        x0, y0 = l_rock[i]
        x1, y1 = l_rock[(i + 1) % len(l_rock)]
        edge_col = col("ibushi", 1) if (y0 <= 12 and x0 <= 11 and y1 <= 15) else col("kuro", 0)
        bresenham(img, x0, y0, x1, y1, edge_col)

    # Thick jagged white mineral rim on Left Half's tilted top split plane (y: 5..20)
    l_rim_outer = [
        (6, 5), (11, 5), (13, 7), (14, 11), (14, 16),
        (11, 20), (6, 20), (3, 17), (3, 10), (4, 7),
    ]
    d.polygon(l_rim_outer, fill=col("white", 3))
    put_many(img, [(5, 6), (12, 6), (3, 13), (5, 20), (12, 19), (14, 14)], col("white", 1))

    l_rim_inner = [
        (6, 6), (10, 6), (12, 8), (13, 11), (13, 16),
        (11, 19), (6, 19), (4, 16), (4, 10), (5, 7),
    ]
    d.polygon(l_rim_inner, fill=col("white", 6))
    # Shade right-side mineral band slightly
    vline(img, 13, 10, 16, col("white", 4))
    put_many(img, [(12, 8), (12, 17), (11, 19), (6, 19)], col("white", 5))

    # Hollow crystal cavity on Left Half
    l_cavity = [
        (7, 7), (10, 7), (12, 9), (12, 15),
        (10, 18), (6, 18), (5, 15), (5, 10),
    ]
    d.polygon(l_cavity, fill=col("ink", 0))
    # Amethyst base crust lining the white quartz rim
    for i in range(len(l_cavity)):
        x0, y0 = l_cavity[i]
        x1, y1 = l_cavity[(i + 1) % len(l_cavity)]
        bresenham(img, x0, y0, x1, y1, col("rooftile", 1) if i % 2 == 0 else col("ink", 2))

    # Deep off-center dark crevices (strictly NO round center dot)
    put_many(img, [(8, 11), (9, 11), (9, 12), (8, 13), (9, 13), (10, 13), (9, 14)], col("ink", 0))
    put_many(img, [(7, 13), (10, 11), (8, 14)], col("ink", 1))

    # Inward-pointing spiky purple crystals on Left Half (8 sharp prisms with bright tips)
    # 1. Top-left spike -> down-right
    put_many(img, [(6, 8), (7, 8)], col("pink", 3))
    put_many(img, [(6, 9), (7, 9)], col("pink", 2))
    put(img, 7, 10, col("navy", 5))
    put(img, 8, 10, col("white", 6))
    # 2. Top spike -> down
    put_many(img, [(9, 7), (9, 8)], col("pink", 3))
    put_many(img, [(10, 7), (10, 8)], col("rooftile", 1))
    put(img, 9, 9, col("pink", 4))
    put(img, 9, 10, col("white", 6))
    # 3. Upper-right spike -> down-left
    put_many(img, [(11, 9), (12, 9)], col("navy", 4))
    put_many(img, [(11, 10), (12, 10)], col("ink", 2))
    put(img, 10, 10, col("pink", 5))
    # 4. Mid-left spike -> right
    put_many(img, [(5, 11), (6, 11), (7, 12)], col("pink", 4))
    put_many(img, [(5, 12), (6, 12)], col("pink", 2))
    put(img, 6, 13, col("rooftile", 1))
    put(img, 8, 12, col("white", 6))
    # 5. Mid-right spike -> left
    put_many(img, [(12, 12), (11, 12)], col("pink", 2))
    put_many(img, [(12, 13), (11, 13)], col("rooftile", 1))
    put(img, 10, 12, col("white", 5))
    # 6. Lower-left spike -> up-right
    put_many(img, [(5, 15), (6, 15)], col("navy", 5))
    put_many(img, [(6, 16), (7, 15)], col("navy", 4))
    put(img, 7, 14, col("white", 6))
    # 7. Bottom spike -> up
    put_many(img, [(7, 18), (8, 17)], col("pink", 3))
    put_many(img, [(8, 18), (9, 17)], col("rooftile", 1))
    put(img, 8, 16, col("pink", 4))
    put(img, 8, 15, col("pink", 5))
    # 8. Lower-right spike -> up-left
    put_many(img, [(11, 16), (11, 17)], col("pink", 2))
    put(img, 10, 17, col("ink", 2))
    put(img, 10, 16, col("pink", 3))
    put(img, 10, 15, col("white", 6))

    # 3. RIGHT HALF OF SPLIT BOULDER (x: 16..30, y: 5..28) - tilted outward right
    r_rock = [
        (19, 5), (25, 5), (28, 8), (30, 13), (30, 21),
        (28, 26), (22, 28), (17, 26), (16, 21), (16, 13), (17, 8),
    ]
    d.polygon(r_rock, fill=col("ibushi", 2))

    # Chiseled rock facets on Right Half (shaded darker on right/bottom per top-left light)
    d.polygon([(17, 21), (22, 22), (22, 28), (17, 26), (16, 21)], fill=col("ibushi", 3))
    d.polygon([(22, 22), (29, 18), (30, 21), (28, 26), (22, 28)], fill=col("ibushi", 1))
    d.polygon([(28, 9), (30, 13), (30, 20), (28, 18)], fill=col("ibushi", 1))
    hline(img, 18, 22, 23, col("ibushi", 4))
    hline(img, 23, 27, 24, col("ibushi", 2))
    put_many(img, [(25, 25), (26, 25), (27, 23), (29, 16), (29, 17), (21, 26)], col("kuro", 1))

    for i in range(len(r_rock)):
        x0, y0 = r_rock[i]
        x1, y1 = r_rock[(i + 1) % len(r_rock)]
        edge_col = col("ibushi", 1) if (y0 <= 9 and y1 <= 9) else col("kuro", 0)
        bresenham(img, x0, y0, x1, y1, edge_col)

    # Thick jagged white mineral rim on Right Half's tilted top split plane (y: 6..21)
    r_rim_outer = [
        (19, 6), (25, 6), (27, 9), (28, 13), (27, 18),
        (24, 21), (19, 21), (17, 18), (17, 12), (18, 8),
    ]
    d.polygon(r_rim_outer, fill=col("white", 3))
    put_many(img, [(18, 7), (26, 7), (28, 15), (25, 20), (18, 20)], col("white", 1))

    r_rim_inner = [
        (20, 7), (24, 7), (26, 9), (27, 13), (26, 17),
        (24, 20), (19, 20), (18, 17), (18, 12), (19, 8),
    ]
    d.polygon(r_rim_inner, fill=col("white", 5))
    hline(img, 20, 24, 7, col("white", 6))
    vline(img, 18, 11, 17, col("white", 6))
    hline(img, 20, 24, 20, col("white", 6))
    vline(img, 27, 11, 15, col("white", 3))

    # Hollow crystal cavity on Right Half
    r_cavity = [
        (20, 8), (24, 8), (26, 10), (26, 16),
        (24, 19), (20, 19), (19, 16), (19, 10),
    ]
    d.polygon(r_cavity, fill=col("ink", 0))
    for i in range(len(r_cavity)):
        x0, y0 = r_cavity[i]
        x1, y1 = r_cavity[(i + 1) % len(r_cavity)]
        bresenham(img, x0, y0, x1, y1, col("ink", 2) if i % 2 == 0 else col("rooftile", 1))

    # Deep jagged violet abyss between crystal tips (no round center dot)
    put_many(img, [(22, 12), (23, 12), (21, 13), (22, 13), (22, 14), (23, 14), (22, 15)], col("ink", 0))
    put_many(img, [(21, 12), (21, 14), (23, 15)], col("ink", 1))

    # Inward-pointing spiky purple crystals on Right Half (9 sharp prisms with bright tips)
    # 1. Top-left spike -> down-right
    put_many(img, [(19, 9), (20, 9)], col("pink", 3))
    put_many(img, [(19, 10), (20, 10)], col("pink", 2))
    put(img, 21, 11, col("white", 6))
    # 2. Top-mid spike -> down
    put_many(img, [(22, 8), (22, 9)], col("navy", 5))
    put_many(img, [(23, 8), (23, 9)], col("ink", 2))
    put(img, 22, 10, col("pink", 4))
    put(img, 22, 11, col("white", 6))
    # 3. Top-right spike -> down-left
    put_many(img, [(25, 9), (24, 10)], col("pink", 3))
    put_many(img, [(25, 10), (25, 11)], col("rooftile", 1))
    put(img, 24, 11, col("pink", 5))
    # 4. Left-upper spike -> right
    put_many(img, [(19, 12), (20, 12)], col("pink", 4))
    put(img, 19, 13, col("rooftile", 1))
    put(img, 20, 13, col("white", 6))
    # 5. Right-mid spike -> left
    put_many(img, [(26, 12), (25, 12)], col("navy", 4))
    put_many(img, [(26, 13), (25, 13)], col("ink", 2))
    put(img, 24, 13, col("pink", 3))
    put(img, 23, 13, col("white", 5))
    # 6. Left-lower spike -> up-right
    put(img, 19, 15, col("navy", 5))
    put_many(img, [(19, 16), (20, 16)], col("navy", 3))
    put(img, 20, 15, col("pink", 5))
    # 7. Bottom-left spike -> up
    put_many(img, [(20, 18), (21, 18)], col("pink", 3))
    put(img, 21, 17, col("pink", 4))
    put(img, 21, 16, col("white", 6))
    # 8. Bottom-mid spike -> up
    put_many(img, [(23, 19), (23, 18)], col("pink", 2))
    put(img, 24, 18, col("rooftile", 1))
    put(img, 23, 17, col("pink", 3))
    put(img, 23, 16, col("pink", 5))
    # 9. Lower-right spike -> up-left
    put_many(img, [(26, 15), (25, 16)], col("pink", 2))
    put(img, 25, 15, col("pink", 3))
    put(img, 24, 15, col("white", 6))

    # 4. Small detached crystal/stone shard in front of the split cleft
    put_many(img, [(14, 28), (15, 28), (16, 28), (15, 29)], col("kuro", 0))
    put(img, 15, 27, col("ibushi", 3))
    put(img, 14, 27, col("pink", 4))

    return img


def draw_bottle_rocker() -> Image.Image:
    """48x32 clear round glass flask with long narrow neck & amber liquid in a red leather sling on oak rockers."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under back and front oak rockers
    hline(img, 13, 33, 21, col("asphalt", 0))
    hline(img, 17, 29, 21, col("darkwood", 0))

    hline(img, 10, 37, 29, col("asphalt", 0))
    hline(img, 14, 33, 29, col("darkwood", 0))
    hline(img, 15, 32, 30, col("asphalt", 0))
    hline(img, 19, 28, 30, col("darkwood", 0))

    # 2. BACK OAK ROCKER RUNNER (3/4 far runner, curved tips rising at left x:5..8 and right x:39..41)
    for x in range(5, 42):
        dx = (x - 23.5) / 18.5
        y_top = int(round(18.5 - 7.5 * (dx * dx)))
        # Keep right tip at y>=12 so cork/neck mouth at y:6..11 stands clear above it
        if x >= 38:
            y_top = max(y_top, 12)
        put(img, x, y_top - 1, col("wood", 0))
        put(img, x, y_top, col("cedar", 5) if x < 16 else col("cedar", 4))
        put(img, x, y_top + 1, col("floorwood", 2))
        put(img, x, y_top + 2, col("wood", 2))
        put(img, x, y_top + 3, col("wood", 0))

    # Rolled scroll tips on Back Rocker ends
    put_many(img, [(4, 10), (4, 11), (4, 12), (5, 9), (6, 9)], col("wood", 0))
    put_many(img, [(5, 10), (6, 10)], col("cedar", 5))
    put(img, 5, 11, col("floorwood", 2))

    put_many(img, [(42, 12), (42, 13), (42, 14), (41, 11), (40, 11)], col("wood", 0))
    put_many(img, [(41, 12), (40, 12)], col("cedar", 4))
    put(img, 41, 13, col("wood", 2))

    # 3. 3/4 WOODEN CRADLE CROSS-STRETCHERS & BACK UPRIGHTS
    # Left angled stretcher connecting back runner (10,15) to front runner (7,21)
    for step in range(7):
        sx = 10 - (step // 2)
        sy = 15 + step
        put(img, sx - 1, sy, col("wood", 0))
        put(img, sx, sy, col("cedar", 4))
        put(img, sx + 1, sy, col("floorwood", 2))
        put(img, sx + 2, sy, col("wood", 0))

    # Right angled stretcher connecting back runner (37,15) to front runner (35,22)
    for step in range(8):
        sx = 37 - (step // 3)
        sy = 15 + step
        put(img, sx - 1, sy, col("wood", 0))
        put(img, sx, sy, col("cedar", 3))
        put(img, sx + 1, sy, col("wood", 2))
        put(img, sx + 2, sy, col("wood", 0))

    # Back-left and back-right oak sling posts + red leather back strap loops
    for px_post in (11, 29):
        vline(img, px_post - 1, 9, 16, col("wood", 0))
        vline(img, px_post, 9, 16, col("cedar", 4))
        vline(img, px_post + 1, 9, 16, col("wood", 3))
        vline(img, px_post + 2, 9, 16, col("wood", 0))
        hline(img, px_post, px_post + 1, 8, col("wood", 0))
        # Red leather strap tab looped over back post
        put_many(img, [(px_post, 10), (px_post + 1, 10)], col("red", 3))
        put_many(img, [(px_post, 11), (px_post + 1, 11)], col("red", 1))

    # Back prong of the right wooden Y-cradle neck support (x: 34..36, y: 7..16)
    vline(img, 34, 7, 16, col("wood", 0))
    vline(img, 35, 7, 16, col("cedar", 4))
    vline(img, 36, 7, 16, col("wood", 2))
    vline(img, 37, 8, 16, col("wood", 0))
    put(img, 35, 6, col("wood", 0))
    put(img, 36, 7, col("wood", 0))

    # Back interior shadow of red leather hammock behind lower glass belly
    d.polygon([(12, 12), (29, 12), (29, 19), (12, 19)], fill=col("red", 0))
    d.polygon([(13, 13), (28, 13), (28, 18), (13, 18)], fill=col("red", 1))

    # 4. CLEAR ROUND GLASS FLASK WITH LONG NARROW NECK & COLORED AMBER LIQUID INSIDE
    # Geometry:
    # - Round glass bulb centered at (20.5, 12.5) with rx=9.1, ry=8.5 (x: 11..30, y: 4..21)
    # - Long narrow straight glass neck from (28.0, 11.4) to (40.5, 9.0), half-width = 2.35 (5px thin tube)
    # - Flared glass lip collar at x: 40..41 (7px tall ring)
    cx, cy = 20.5, 12.5
    rx, ry = 9.1, 8.5

    nx0, ny0 = 27.5, 11.4
    nx1, ny1 = 40.5, 9.0
    ndx, ndy = nx1 - nx0, ny1 - ny0
    nlen2 = ndx * ndx + ndy * ndy

    flask_mask: set[tuple[int, int]] = set()
    bulb_mask: set[tuple[int, int]] = set()
    neck_mask: set[tuple[int, int]] = set()
    collar_mask: set[tuple[int, int]] = set()

    for y in range(2, 24):
        for x in range(10, 44):
            # Bulb test
            b_dist = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            in_b = b_dist <= 1.0

            # Long narrow neck test
            t = ((x - nx0) * ndx + (y - ny0) * ndy) / nlen2
            in_n = False
            in_c = False
            if 0.0 <= t <= 1.02:
                px_line = nx0 + t * ndx
                py_line = ny0 + t * ndy
                perp = math.hypot(x - px_line, y - py_line)
                if perp <= 2.35 and x <= 40:
                    in_n = True
                if 39.6 <= x <= 41.3 and perp <= 3.35:
                    in_c = True

            if in_b or in_n or in_c:
                flask_mask.add((x, y))
                if in_b:
                    bulb_mask.add((x, y))
                if in_n:
                    neck_mask.add((x, y))
                if in_c:
                    collar_mask.add((x, y))

    # Classify outline (1px outer boundary) and inner glass wall (1px pale glass thickness)
    outline_px: set[tuple[int, int]] = set()
    for x, y in flask_mask:
        if any((x + ox, y + oy) not in flask_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            outline_px.add((x, y))

    inner_flask = flask_mask - outline_px
    wall_px: set[tuple[int, int]] = set()
    for x, y in inner_flask:
        if (x, y) not in collar_mask:
            if any((x + ox, y + oy) in outline_px for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                wall_px.add((x, y))

    cavity_px = inner_flask - wall_px

    # Render pale clear glass interior (air-filled upper dome + long narrow neck bore)
    for x, y in cavity_px:
        if (x, y) in collar_mask:
            put(img, x, y, col("glass", 6) if y <= 9 else col("glass", 4))
        elif x >= 29:
            # Long narrow transparent glass neck bore
            t = ((x - nx0) * ndx + (y - ny0) * ndy) / nlen2
            py_line = ny0 + t * ndy
            put(img, x, y, col("glass", 5) if y <= py_line else col("glass", 4))
        else:
            # Upper empty glass dome (pale icy cyan-white glass)
            if x + y < 29:
                put(img, x, y, col("coolwhite", 3))
            elif y <= 9:
                put(img, x, y, col("glass", 5))
            else:
                put(img, x, y, col("glass", 4))

    # Render glowing amber/golden liquid inside the lower half of the round glass bulb cavity
    # Include a horizontal 3/4 top-down elliptical meniscus surface at y ~ 12.2
    mcx, mcy = 20.5, 12.2
    mrx, mry = 7.3, 1.85
    for x, y in cavity_px:
        if (x, y) in bulb_mask and x <= 28:
            m_dist = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
            if m_dist <= 1.0:
                # 3/4 top-down liquid surface plane (meniscus)
                if m_dist >= 0.58:
                    put(img, x, y, col("yellow", 5) if x <= 22 else col("yellow", 4))
                else:
                    put(img, x, y, col("yellow", 4) if x <= 21 else col("orange", 4))
            elif y > mcy:
                # Deep colored amber liquid body inside the pale glass wall
                if x <= 18 and y <= 15:
                    put(img, x, y, col("orange", 4))
                elif x + y <= 36:
                    put(img, x, y, col("orange", 3))
                elif x + y <= 40:
                    put(img, x, y, col("orange", 2))
                else:
                    put(img, x, y, col("orange", 1))

    # Internal golden caustic bounce highlight near lower-right liquid edge
    for cx_pt, cy_pt in ((24, 18), (25, 17), (26, 16), (23, 18)):
        if (cx_pt, cy_pt) in cavity_px:
            put(img, cx_pt, cy_pt, col("yellow", 4))

    # Render continuous 1px pale glass wall thickness wrapping around both air and liquid
    for x, y in wall_px:
        if y <= 10 or (x <= 15 and y <= 15):
            put(img, x, y, col("glass", 6))
        elif y <= 15:
            put(img, x, y, col("glass", 5))
        else:
            put(img, x, y, col("glass", 4))

    # Flared glass lip collar shading (x: 40..41)
    for x, y in collar_mask:
        if (x, y) not in outline_px:
            put(img, x, y, col("glass", 6) if y <= 8 else col("glass", 5))

    # Cork stopper inserted into the mouth of the long narrow glass neck (x: 41..44, y: 7..10)
    # Subtle cork end visible through pale glass inside mouth (x: 39..40)
    put_many(img, [(39, 8), (39, 9), (40, 8), (40, 9)], col("straw", 3))
    # Protruding cork stopper
    d.rectangle([42, 7, 44, 10], fill=col("cedar", 5))
    hline(img, 42, 43, 7, col("straw", 4))
    hline(img, 42, 43, 8, col("straw", 5))
    hline(img, 42, 44, 10, col("cedar", 2))
    put_many(img, [(42, 6), (43, 6), (44, 7), (45, 8), (45, 9), (44, 10), (43, 11), (42, 11)], col("cedar", 0))

    # Render dark glass outline around the flask silhouette
    for x, y in outline_px:
        if x >= 42:
            continue
        if y <= 9 and x <= 26:
            put(img, x, y, col("glass", 1))
        elif y <= 8 and x <= 40:
            put(img, x, y, col("glass", 1))
        else:
            put(img, x, y, col("glass", 0))

    # Crisp pure-white specular glass highlights on upper-left bulb dome, neck tube, and flared lip
    put_many(
        img,
        [(16, 6), (17, 6), (18, 6), (19, 6), (15, 7), (16, 7), (14, 8), (15, 8), (14, 9)],
        col("white", 6),
    )
    put_many(img, [(20, 6), (17, 7), (13, 9), (14, 10)], col("coolwhite", 5))
    put(img, 13, 11, col("white", 6))

    # Specular white streak along top of long narrow glass neck
    neck_glints = [
        (29, 10), (30, 10), (31, 9), (32, 9), (33, 9),
        (34, 9), (35, 8), (36, 8), (37, 8), (38, 8), (39, 7),
    ]
    for idx, (gx, gy) in enumerate(neck_glints):
        put(img, gx, gy, col("white", 6) if idx % 3 != 2 else col("coolwhite", 5))
    put_many(img, [(40, 6), (40, 7), (41, 7)], col("white", 6))

    # 5. RED LEATHER SLING (cradling the lower underside of the flask between front & back oak posts)
    for x in range(12, 30):
        dx = (x - 20.5) / 9.0
        # Curved hammock top edge stays low (y:17 in middle) so amber liquid & meniscus stay unobstructed
        y_sling_top = int(round(17.4 - 2.3 * (dx * dx)))
        y_sling_bot = int(round(22.2 - 2.0 * (dx * dx)))

        put(img, x, y_sling_top, col("red", 0))
        put(img, x, y_sling_top + 1, col("red", 4) if x <= 23 else col("red", 3))
        for sy in range(y_sling_top + 2, y_sling_bot):
            if sy == y_sling_bot - 1 and x % 2 == 0:
                # Light leather saddle-stitching detail
                put(img, x, sy, col("red", 4) if x <= 21 else col("red", 3))
            elif x <= 18:
                put(img, x, sy, col("red", 3) if sy == y_sling_top + 2 else col("red", 2))
            elif x <= 24:
                put(img, x, sy, col("red", 2))
            else:
                put(img, x, sy, col("red", 1))
        put(img, x, y_sling_bot, col("red", 0))

    # 6. FRONT WOODEN CRADLE POSTS & NOTCHED NECK SUPPORT
    # Front-left oak sling post (x: 9..12, y: 15..24) & Front-right oak sling post (x: 29..32, y: 15..24)
    for px_post in (10, 30):
        vline(img, px_post - 1, 15, 24, col("wood", 0))
        vline(img, px_post, 15, 24, col("cedar", 5))
        vline(img, px_post + 1, 15, 24, col("floorwood", 3))
        vline(img, px_post + 2, 15, 24, col("wood", 0))
        hline(img, px_post, px_post + 1, 14, col("wood", 0))
        hline(img, px_post, px_post + 1, 15, col("cedar", 6))
        # Red leather strap wrap + golden brass rivet on front post
        hline(img, px_post, px_post + 1, 16, col("red", 3))
        hline(img, px_post, px_post + 1, 17, col("red", 2))
        put(img, px_post, 16, col("yellow", 5))
        put(img, px_post + 1, 17, col("yellow", 3))

    # Front prong of the carved oak Y-notch cradling the long narrow glass neck (x: 33..36, y: 11..23)
    vline(img, 33, 11, 22, col("wood", 0))
    vline(img, 34, 11, 22, col("cedar", 5))
    vline(img, 35, 12, 22, col("floorwood", 3))
    vline(img, 36, 11, 22, col("wood", 0))
    put(img, 34, 10, col("wood", 0))
    put(img, 35, 11, col("wood", 0))

    # 7. FRONT OAK ROCKER RUNNER (x: 2..45, curved tips rising steeply at either end, 3/4 top + front planes)
    for x in range(3, 45):
        dx = (x - 23.5) / 21.0
        y_top = int(round(24.0 - 9.5 * (dx * dx)))

        # Dark wood upper outline
        put(img, x, y_top - 1, col("wood", 2) if x < 12 else col("wood", 0))
        # Visible 3/4 top wood plane (2px thick)
        put(img, x, y_top, col("cedar", 6) if x < 14 else col("cedar", 5))
        grain_top = col("cedar", 4) if (x % 5 != 0) else col("cedar", 3)
        put(img, x, y_top + 1, grain_top)
        # Shaded vertical front oak face (2px tall)
        put(img, x, y_top + 2, col("floorwood", 3) if x < 24 else col("floorwood", 2))
        put(img, x, y_top + 3, col("floorwood", 2) if x < 20 else col("wood", 2))
        # Dark wood bottom outline
        put(img, x, y_top + 4, col("wood", 0))

    # Carved rising scroll tips at left (x: 2..4) and right (x: 43..45) ends of Front Rocker
    put_many(img, [(2, 13), (2, 14), (2, 15), (2, 16), (3, 12), (4, 12), (3, 17)], col("wood", 0))
    put_many(img, [(3, 13), (4, 13), (3, 14)], col("cedar", 6))
    put_many(img, [(3, 15), (3, 16)], col("floorwood", 3))

    put_many(img, [(45, 13), (45, 14), (45, 15), (45, 16), (44, 12), (43, 12), (44, 17)], col("wood", 0))
    put_many(img, [(44, 13), (43, 13), (44, 14)], col("cedar", 5))
    put_many(img, [(44, 15), (44, 16)], col("wood", 2))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-violet-geode", (32, 32), draw_violet_geode()),
        ("fa-bottle-rocker", (48, 32), draw_bottle_rocker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()