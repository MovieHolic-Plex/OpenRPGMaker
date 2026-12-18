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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    x, y = int(x), int(y)
    if 0 <= x < img.width and 0 <= y < img.height and col is not None:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(int(y1), int(y2) + 1):
        hline(img, x1, x2, y, col)


def composite_outlined(img, layer, outline_col, skip_outline_fn=None):
    for (x, y) in list(layer.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in layer:
                if skip_outline_fn is not None and skip_outline_fn(nx, ny):
                    continue
                put(img, nx, ny, outline_col)
    for (x, y), col in layer.items():
        put(img, x, y, col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-strawberry-picking-sled (48x32)
# ---------------------------------------------------------------------------
def draw_large_strawberry(img, cx, cy, variant=0):
    red = PAL["red"]
    maple = PAL["maple"]
    fol = PAL["foliage"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]

    # Variants control orientation so packed berries read individually
    berry_pixels = {}
    cap_pixels = {}

    if variant % 3 == 0:
        # Pointing down-right, leafy cap upper-left
        shape = [
            (-1, -1, red[4]), (0, -1, red[5]), (1, -1, red[4]), (2, -1, red[3]),
            (-2, 0, red[4]), (-1, 0, red[5]), (0, 0, red[4]), (1, 0, red[3]), (2, 0, red[2]),
            (-1, 1, red[3]), (0, 1, red[3]), (1, 1, red[3]), (2, 1, red[2]), (3, 1, red[1]),
            (0, 2, red[2]), (1, 2, red[2]), (2, 2, red[1]),
        ]
        seeds = [(0, 1, straw[4]), (2, 0, yellow[4])]
        cap = [(-2, -2, fol[5]), (-1, -2, fol[4]), (-2, -1, fol[3]), (0, -2, fol[3])]
    elif variant % 3 == 1:
        # Pointing down-left, leafy cap upper-right
        shape = [
            (-2, -1, red[4]), (-1, -1, red[5]), (0, -1, red[4]), (1, -1, red[3]),
            (-2, 0, red[4]), (-1, 0, red[4]), (0, 0, red[3]), (1, 0, red[2]), (2, 0, red[2]),
            (-3, 1, red[3]), (-2, 1, red[3]), (-1, 1, red[3]), (0, 1, red[2]), (1, 1, red[1]),
            (-2, 2, red[2]), (-1, 2, red[2]), (0, 2, red[1]),
        ]
        seeds = [(-2, 0, yellow[4]), (0, 1, straw[4])]
        cap = [(1, -2, fol[5]), (2, -2, fol[3]), (0, -2, fol[4]), (2, -1, fol[2])]
    else:
        # Plump heart pointing straight down
        shape = [
            (-2, -1, red[4]), (-1, -1, red[5]), (0, -1, red[4]), (1, -1, red[3]), (2, -1, red[2]),
            (-2, 0, red[4]), (-1, 0, red[4]), (0, 0, red[3]), (1, 0, red[3]), (2, 0, red[1]),
            (-1, 1, red[3]), (0, 1, red[3]), (1, 1, red[2]),
            (-1, 2, red[2]), (0, 2, red[1]),
        ]
        seeds = [(-1, 1, yellow[4]), (1, 0, straw[4])]
        cap = [(-1, -2, fol[5]), (0, -2, fol[4]), (1, -2, fol[3]), (0, -1, fol[2])]

    for dx, dy, c in shape:
        berry_pixels[(cx + dx, cy + dy)] = c
    for dx, dy, c in seeds:
        berry_pixels[(cx + dx, cy + dy)] = c
    composite_outlined(img, berry_pixels, maple[0])

    for dx, dy, c in cap:
        cap_pixels[(cx + dx, cy + dy)] = c
    for (x, y) in list(cap_pixels.keys()):
        for ox, oy in ((-1, 0), (1, 0), (0, -1)):
            if (x + ox, y + oy) not in cap_pixels and (x + ox, y + oy) not in berry_pixels:
                put(img, x + ox, y + oy, fol[0])
    for (x, y), c in cap_pixels.items():
        put(img, x, y, c)


def make_strawberry_picking_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    red = PAL["red"]
    fol = PAL["foliage"]

    # 1. Soft opaque ground contact shadows under runners and suspended tray
    hline(img, 9, 45, 10, pavement[0])
    hline(img, 12, 43, 24, pavement[0])
    hline(img, 11, 43, 25, ink[0])
    hline(img, 7, 45, 29, ink[0])
    hline(img, 10, 43, 30, pavement[0])

    # 2. Far straw-colored runner (sits behind/above the tray, nose extends past front weave x=10)
    # Straight ski section (x=10..44, y=6..9) + upturned heel (x=45..46)
    hline(img, 10, 44, 6, straw[0])
    hline(img, 10, 25, 7, straw[5])
    hline(img, 26, 44, 7, straw[4])
    hline(img, 10, 28, 8, straw[3])
    hline(img, 29, 44, 8, straw[2])
    hline(img, 9, 44, 9, straw[0])
    # Far runner rear heel turn-up
    put(img, 45, 5, straw[0])
    put(img, 45, 6, straw[4])
    put(img, 45, 7, straw[2])
    put(img, 45, 8, straw[0])
    put(img, 46, 5, straw[0])
    put(img, 46, 6, straw[0])

    # Far runner curved nose (x=3..10, y=1..9) extending past front weave at x=10
    far_nose_map = {
        1: [(4, 0), (5, 0), (6, 0)],
        2: [(3, 0), (4, 5), (5, 5), (6, 4), (7, 0)],
        3: [(3, 0), (4, 5), (5, 3), (6, 0)],
        4: [(3, 0), (4, 4), (5, 3), (6, 0)],
        5: [(3, 0), (4, 4), (5, 3), (6, 4), (7, 0), (8, 0)],
        6: [(4, 0), (5, 2), (6, 3), (7, 5), (8, 5), (9, 0)],
        7: [(5, 0), (6, 2), (7, 3), (8, 4), (9, 5)],
        8: [(6, 0), (7, 0), (8, 2), (9, 3)],
        9: [(8, 0)],
    }
    for y, row in far_nose_map.items():
        for x, idx in row:
            put(img, x, y, straw[idx])

    # Far wooden cross-struts connecting far runner to tray
    for sx in (16, 38):
        put(img, sx - 1, 7, wood[0])
        put(img, sx, 7, wood[4])
        put(img, sx + 1, 7, wood[2])
        put(img, sx + 2, 7, wood[0])

    # 3. Shallow willow tray (x=10..44, top plane y=8..19, front woven wall y=19..24)
    # Outer dark outline of willow tray
    hline(img, 11, 43, 8, wood[0])
    vline(img, 10, 9, 23, wood[0])
    vline(img, 44, 9, 23, wood[0])
    hline(img, 11, 43, 24, wood[0])

    # Far braided willow rim (y=9, x=11..43)
    for x in range(11, 44):
        c = cedar[5] if x % 3 == 0 else (cedar[4] if x % 3 == 1 else cedar[2])
        if x > 33:
            c = cedar[4] if x % 3 == 0 else (cedar[3] if x % 3 == 1 else cedar[1])
        put(img, x, 9, c)

    # Rear right braided rim (x=42..43, y=9..18)
    for y in range(9, 19):
        put(img, 43, y, cedar[3] if y % 2 == 0 else cedar[1])
        put(img, 42, y, cedar[2] if y % 2 == 0 else wood[2])

    # Dark interior bed of tray before packing strawberries (x=12..41, y=10..18)
    for y in range(10, 19):
        for x in range(12, 42):
            put(img, x, y, red[0] if (x + y) % 2 == 0 else fol[0])

    # 4. Pack tray full of large red strawberries (2 rows of 6 = 12 plump berries)
    back_berries = [(15, 10, 0), (20, 9, 2), (25, 10, 1), (30, 9, 0), (35, 10, 2), (39, 10, 1)]
    for cx, cy, v in back_berries:
        draw_large_strawberry(img, cx, cy, v)

    front_berries = [(15, 15, 2), (20, 14, 0), (25, 15, 1), (30, 14, 2), (35, 15, 0), (39, 14, 1)]
    for cx, cy, v in front_berries:
        draw_large_strawberry(img, cx, cy, v)

    # 5. Front weave & front rim of the shallow willow tray overlapping lower berry bottoms
    # Left (front-end!) braided weave (x=10..12, y=9..23)
    vline(img, 10, 9, 23, wood[0])
    for y in range(9, 19):
        put(img, 11, y, cedar[6] if y % 3 == 0 else (cedar[5] if y % 3 == 1 else cedar[3]))
        put(img, 12, y, cedar[4] if y % 3 == 1 else cedar[2])
    # Front-left rounded basket corner weave (x=11..12, y=19..23)
    for y in range(19, 24):
        put(img, 11, y, cedar[5] if y % 2 == 1 else cedar[3])
        put(img, 12, y, cedar[4] if y % 2 == 0 else cedar[2])

    # Near horizontal braided willow top rim (y=18..19, x=11..43)
    for x in range(12, 43):
        # y=18 upper edge of front braid
        c18 = cedar[5] if x % 3 == 0 else (cedar[3] if x % 3 == 1 else wood[2])
        if x > 32:
            c18 = cedar[4] if x % 3 == 0 else (cedar[2] if x % 3 == 1 else wood[1])
        put(img, x, 18, c18)
        # y=19 full front braided lip
        c19 = cedar[6] if x % 3 == 1 else (cedar[4] if x % 3 == 2 else cedar[3])
        if x > 30:
            c19 = cedar[5] if x % 3 == 1 else (cedar[3] if x % 3 == 2 else cedar[2])
        put(img, x, 19, c19)

    # Front vertical woven willow wall (y=20..23, x=12..43)
    for x in range(12, 44):
        lit = x < 28
        stake = (x - 13) % 4 == 0
        # y=20 shadow tuck under lip + vertical stakes
        if stake:
            put(img, x, 20, cedar[4] if lit else cedar[3])
        else:
            put(img, x, 20, cedar[2] if lit else wood[2])

        # y=21 over-under willow weaver row 1
        even_bay = ((x - 13) // 4) % 2 == 0
        if stake:
            put(img, x, 21, cedar[5] if (even_bay and lit) else (cedar[4] if even_bay else cedar[2]))
        else:
            put(img, x, 21, cedar[5] if (not even_bay and lit) else (cedar[3] if lit else cedar[2]))

        # y=22 over-under willow weaver row 2 (alternated phase)
        if stake:
            put(img, x, 22, cedar[5] if (not even_bay and lit) else (cedar[3] if not even_bay else wood[2]))
        else:
            put(img, x, 22, cedar[4] if (even_bay and lit) else (cedar[3] if lit else cedar[1]))

        # y=23 bottom rolled willow border
        put(img, x, 23, (cedar[3] if x % 2 == 0 else cedar[2]) if lit else (cedar[2] if x % 2 == 0 else wood[2]))

    vline(img, 44, 9, 23, wood[0])
    hline(img, 11, 43, 24, wood[0])

    # 6. Wooden struts bridging from tray bottom onto the near runner
    for sx in (16, 38):
        for dy in (24, 25):
            put(img, sx - 1, dy, wood[0])
            put(img, sx, dy, wood[5] if sx < 25 else wood[4])
            put(img, sx + 1, dy, wood[3] if sx < 25 else wood[2])
            put(img, sx + 2, dy, wood[0])

    # 7. Near straw-colored runner (in front/below tray, y=25..28, curved nose x=1..9, y=15..28)
    hline(img, 9, 44, 25, straw[0])
    hline(img, 9, 27, 26, straw[5])
    hline(img, 28, 44, 26, straw[4])
    hline(img, 9, 25, 27, straw[3])
    hline(img, 26, 44, 27, straw[2])
    hline(img, 8, 44, 28, straw[0])
    # Near runner rear heel turn-up
    put(img, 45, 24, straw[0])
    put(img, 45, 25, straw[4])
    put(img, 45, 26, straw[2])
    put(img, 45, 27, straw[0])
    put(img, 46, 24, straw[0])
    put(img, 46, 25, straw[0])

    # Near runner curved nose extending cleanly past front weave (x=1..9, y=15..28)
    near_nose_map = {
        15: [(3, 0), (4, 0), (5, 0)],
        16: [(2, 0), (3, 5), (4, 5), (5, 4), (6, 0)],
        17: [(1, 0), (2, 5), (3, 4), (4, 3), (5, 3), (6, 0)],
        18: [(1, 0), (2, 5), (3, 3), (4, 0), (5, 0)],
        19: [(1, 0), (2, 5), (3, 3), (4, 0)],
        20: [(1, 0), (2, 5), (3, 3), (4, 0)],
        21: [(1, 0), (2, 4), (3, 3), (4, 0)],
        22: [(2, 0), (3, 4), (4, 3), (5, 0)],
        23: [(3, 0), (4, 4), (5, 3), (6, 0)],
        24: [(4, 0), (5, 4), (6, 5), (7, 0)],
        25: [(5, 0), (6, 4), (7, 5), (8, 0)],
        26: [(6, 0), (7, 3), (8, 5)],
        27: [(7, 0), (8, 2)],
    }
    for y, row in near_nose_map.items():
        for x, idx in row:
            put(img, x, y, straw[idx])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-rhubarb-pie-safe (32x32)
# ---------------------------------------------------------------------------
def make_rhubarb_pie_safe():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    pink = PAL["pink"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    maple = PAL["maple"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the low round wooden board
    for y in range(21, 31):
        for x in range(3, 30):
            dx = (x - 16.0) / 13.5
            dy = (y - 25.8) / 4.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.78 else pavement[0])

    # 2. Low round wooden board in 3/4 top-down ellipse (cx=15.5, cy=22.8, rx=13.5, ry=5.0) + 2px front thickness
    board_top = set()
    for y in range(17, 29):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 22.8) / 5.0
            if dx * dx + dy * dy <= 1.0:
                board_top.add((x, y))

    # Draw 2px front rim thickness below board_top
    for (x, y) in board_top:
        for drop in (1, 2):
            ny = y + drop
            if (x, ny) not in board_top:
                is_bottom = (x, ny + 1) not in {(bx, by + 2) for (bx, by) in board_top}
                if drop == 2 or x in (2, 29) or is_bottom:
                    put(img, x, ny, wood[0])
                else:
                    if x < 11:
                        put(img, x, ny, floorwood[3])
                    elif x < 21:
                        put(img, x, ny, floorwood[2])
                    else:
                        put(img, x, ny, wood[2])

    # Draw top plane of round wooden board
    for (x, y) in sorted(board_top):
        is_back_edge = (x, y - 1) not in board_top
        is_side_edge = (x - 1, y) not in board_top or (x + 1, y) not in board_top
        is_front_bevel = (x, y + 1) not in board_top
        if (is_back_edge and y <= 23) or (is_side_edge and y <= 23):
            put(img, x, y, wood[0])
        elif is_front_bevel:
            put(img, x, y, floorwood[5] if x < 14 else (floorwood[4] if x < 22 else floorwood[3]))
        else:
            # Woodgrain + cast shadow under dome cavity
            in_dome_shadow = 6 <= x <= 25 and 18 <= y <= 24
            if in_dome_shadow:
                put(img, x, y, wood[2] if (x + y) % 3 != 0 else wood[3])
            else:
                if x < 11 and y < 24:
                    c = floorwood[5] if (y % 2 == 0 and x % 3 != 0) else floorwood[4]
                elif x < 21:
                    c = floorwood[4] if (y % 2 == 0 and (x + y) % 4 == 0) else floorwood[3]
                else:
                    c = floorwood[3] if y % 2 == 0 else floorwood[2]
                put(img, x, y, c)

    # 3. Dark recessed interior cavity underneath the raised front edge of the wicker dome
    def dome_y_top(x):
        dx = (x - 15.5) / 11.6
        if abs(dx) > 1.0:
            return None
        return int(round(20.0 - 16.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def dome_y_front_rim(x):
        dx = (x - 15.5) / 11.5
        return int(round(14.0 + 6.0 * dx * dx))

    for x in range(5, 27):
        y_rim = dome_y_front_rim(x)
        dx = (x - 15.5) / 11.5
        y_back = int(round(20.5 + 1.5 * (1.0 - dx * dx)))
        for y in range(y_rim, y_back + 1):
            put(img, x, y, darkwood[0] if y <= y_rim + 2 else (darkwood[1] if x % 2 == 0 else wood[1]))

    # Small wooden prop block on the right holding the front rim raised (x=24..25, y=17..21)
    rect(img, 24, 17, 25, 21, wood[0])
    vline(img, 24, 18, 20, cedar[4])
    vline(img, 25, 18, 20, wood[2])

    # 4. Wedge of pink rhubarb pie sitting on the board beneath the raised front edge (x=8..22, y=17..26)
    draw = ImageDraw.Draw(img)
    # Cast shadow of pie wedge onto wooden board
    hline(img, 9, 19, 26, wood[1])
    hline(img, 18, 21, 25, wood[1])

    # Front vertical cut face of pie slice: from tip (9, 22) to front-right corner (18, 23), 3px deep
    for x in range(9, 19):
        t = (x - 9) / 9.0
        y_cut_top = int(round(22.0 + 1.0 * t))
        # Pink rhubarb filling on vertical cut face
        put(img, x, y_cut_top + 1, pink[4] if x < 13 else (pink[3] if x % 2 == 0 else pink[2]))
        # Thin golden baked bottom crust + pink filling drips
        put(img, x, y_cut_top + 2, cedar[4] if x % 2 == 0 else floorwood[3])
        # Dark outline at base of slice
        put(img, x, y_cut_top + 3, wood[0])
    vline(img, 8, 22, 24, pink[0])

    # Top triangular wedge of pink pie filling: (9, 22) -> (18, 17) -> (19, 23)
    draw.polygon([(9, 22), (18, 17), (19, 23)], fill=pink[3])
    # Add luscious pink filling highlights, darker berry pockets, and golden lattice crust strips
    for y in range(17, 24):
        for x in range(9, 20):
            if img.getpixel((x, y)) == pink[3]:
                if (x + y) == 32 or (x + y) == 36:
                    # Golden baked lattice pastry strips across top of pink wedge
                    put(img, x, y, straw[5] if x < 15 else cedar[5])
                elif x < 14 and (x + y) % 2 == 0:
                    put(img, x, y, pink[5] if y >= 21 else pink[4])
                elif (x * 3 + y) % 5 == 0:
                    put(img, x, y, pink[2])
                else:
                    put(img, x, y, pink[4] if x < 15 else pink[3])

    # Crisp cut-edge outline along back-left of pie wedge against dark cavity
    for x in range(9, 19):
        yk = int(round(22.0 - 5.0 * ((x - 9) / 9.0)))
        put(img, x, yk - 1, pink[0])

    # Plump curved golden outer pastry crust on right end of pie wedge (from (18, 17) curving to (18, 23))
    crust_pts = [
        (18, 17, cedar[6]), (19, 17, straw[5]), (20, 18, straw[5]), (19, 18, cedar[5]),
        (20, 19, cedar[6]), (21, 19, cedar[5]), (20, 20, cedar[5]), (21, 20, orange[3]),
        (19, 21, cedar[5]), (20, 21, cedar[4]), (21, 21, floorwood[3]),
        (18, 22, cedar[5]), (19, 22, cedar[4]), (20, 22, floorwood[2]),
        (18, 23, cedar[4]), (19, 23, floorwood[3]),
        (19, 24, floorwood[2]), (20, 23, floorwood[2]),
    ]
    crust_layer = {(x, y): c for (x, y, c) in crust_pts}
    for (x, y), c in crust_layer.items():
        put(img, x, y, c)
    # Outer crust dark outline on right/bottom
    for ox, oy in [(19, 16), (20, 17), (21, 18), (22, 19), (22, 20), (22, 21), (21, 22), (21, 23), (20, 24), (19, 25)]:
        put(img, ox, oy, wood[0])

    # 5. Domed wicker food cover (x=4..27, y=3..20) with upward-arched raised front rim
    for x in range(4, 28):
        yt = dome_y_top(x)
        yf = dome_y_front_rim(x)
        if yt is None:
            continue
        for y in range(yt, yf + 1):
            is_outer = (y == yt) or (x in (4, 27))
            yt_l = dome_y_top(x - 1)
            yt_r = dome_y_top(x + 1)
            if (yt_l is None or y < yt_l) or (yt_r is None or y < yt_r):
                is_outer = True

            if y == yf:
                # Bottom outline of raised braided front lip
                put(img, x, y, straw[0])
            elif y in (yf - 1, yf - 2) and not is_outer:
                # Thick 2px diagonal-braided front wicker rim
                stitch = (x + (yf - y)) % 3
                if x < 19:
                    c = straw[5] if stitch == 0 else (straw[4] if stitch == 1 else straw[2])
                else:
                    c = straw[4] if stitch == 0 else (straw[3] if stitch == 1 else straw[1])
                put(img, x, y, c)
            elif is_outer:
                put(img, x, y, straw[0])
            else:
                # 3D spherical lighting from top-left + woven basket ribs & concentric coils
                nx = (x - 15.5) / 11.5
                ny = (y - 16.0) / 13.5
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                light = -0.58 * nx - 0.55 * ny + 0.60 * nz

                # Radial wicker warp ribs converging toward crown + horizontal coils
                lat_scale = max(0.38, math.sqrt(max(0.1, (y - 2.5) / 16.0)))
                rib_idx = int(round((x - 15.5) / (2.6 * lat_scale)))
                on_rib = abs((x - 15.5) - rib_idx * (2.6 * lat_scale)) < 0.55
                coil_even = (y % 2) == 0

                weave_shift = 0.12 if (on_rib ^ coil_even) else -0.10
                val = light + weave_shift

                if val > 0.52:
                    col = straw[5]
                elif val > 0.25:
                    col = straw[4]
                elif val > -0.02:
                    col = straw[3]
                elif val > -0.28:
                    col = straw[2]
                else:
                    col = straw[1] if coil_even else cedar[1]
                put(img, x, y, col)

    # 6. One broad rhubarb leaf folded over the top of the wicker dome (x=7..23, y=2..12)
    leaf_layer = {}
    # Broad cordate rhubarb leaf draped over upper dome and folding down front-right
    leaf_rows = {
        2: range(11, 19),
        3: range(10, 21),
        4: range(9, 22),
        5: range(8, 22),
        6: range(8, 23),
        7: range(8, 23),
        8: range(9, 23),
        9: range(10, 22),
        10: range(15, 22),
        11: range(18, 21),
    }
    for y, xs in leaf_rows.items():
        for x in xs:
            # Cordate base notch at upper-left where ruby stalk attaches (x=9..10, y=4..5)
            if (x, y) in ((9, 4), (10, 4)):
                continue
            # Scalloped wavy front margin
            if y == 9 and x in (13, 14):
                continue
            # Top-left dome curvature lighting on the folded leaf
            nx = (x - 14.5) / 9.0
            ny = (y - 6.0) / 6.0
            lit = -0.6 * nx - 0.55 * ny
            if lit > 0.35:
                c = fol[6] if (x + y) % 3 == 0 else fol[5]
            elif lit > 0.05:
                c = fol[5] if (x + y) % 2 == 0 else fol[4]
            elif lit > -0.25:
                c = fol[4] if y < 8 else fol[3]
            elif lit > -0.52:
                c = fol[3] if y < 9 else fol[2]
            else:
                c = fol[1]
            leaf_layer[(x, y)] = c

    # Signature rhubarb reddish-pink petiole base & branching central midrib
    midrib = [
        (10, 5, pink[2]), (11, 5, pink[3]), (12, 5, pink[2]),
        (13, 6, moss[4]), (14, 6, fol[6]), (15, 6, fol[6]),
        (16, 7, moss[4]), (17, 8, moss[3]), (18, 9, fol[4]), (19, 10, fol[3]),
        # Lateral veins
        (13, 4, fol[6]), (14, 3, fol[5]),
        (12, 7, fol[5]), (11, 8, fol[4]),
        (17, 5, fol[5]), (18, 4, fol[4]),
    ]
    for vx, vy, vc in midrib:
        if (vx, vy) in leaf_layer:
            leaf_layer[(vx, vy)] = vc

    # Cast 1px contact shadow onto the wicker dome directly beneath the folded front/right leaf edge
    for (lx, ly) in leaf_layer:
        if (lx, ly + 1) not in leaf_layer and ly + 1 < dome_y_front_rim(lx):
            if 6 <= lx <= 24 and ly >= 7:
                put(img, lx, ly + 2, straw[0])

    composite_outlined(img, leaf_layer, fol[0])

    # Short ruby-crimson rhubarb stalk stub peeking at the cordate notch (x=7..10, y=3..5)
    stalk_pixels = {
        (8, 4): pink[3],
        (9, 4): maple[4],
        (9, 5): maple[3],
    }
    composite_outlined(img, stalk_pixels, maple[0], skip_outline_fn=lambda x, y: x >= 10 and y >= 5)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-red-amaryllis-bulb (32x48)
# ---------------------------------------------------------------------------
def draw_strap_leaf(img, p0, p1, p2, half_w_start, half_w_end, shade_bias=0, skip_base_fn=None):
    fol = PAL["foliage"]
    layer = {}
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        # Tangent vector
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-5, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        if ny > 0:
            nx, ny = -nx, -ny

        # Blunt rounded strap-leaf width profile (stays wide, rounds smoothly at tip t > 0.85)
        if t < 0.85:
            hw = half_w_start + (half_w_end - half_w_start) * (t / 0.85)
        else:
            u = (t - 0.85) / 0.15
            hw = half_w_end * math.sqrt(max(0.0, 1.0 - u * u))

        samples = int(math.ceil(hw * 3)) + 2
        for s in range(-samples, samples + 1):
            off = (s / max(1, samples)) * hw
            px = int(round(cx + nx * off))
            py = int(round(cy + ny * off))
            # Top-left lighting across strap width + arch droop darkening near tip
            upper_frac = -off / max(0.4, hw)
            arch_drop = -0.35 * max(0.0, t - 0.55) / 0.45
            val = 0.45 * upper_frac - 0.20 * (px - 15.5) / 14.0 + arch_drop + shade_bias

            if val > 0.28:
                idx = 6 if (0.1 < upper_frac < 0.65 and t < 0.65) else 5
            elif val > 0.05:
                idx = 4
            elif val > -0.18:
                idx = 3
            elif val > -0.40:
                idx = 2
            else:
                idx = 1
            layer[(px, py)] = fol[max(1, min(6, idx))]

    composite_outlined(img, layer, fol[0], skip_outline_fn=skip_base_fn)


def make_red_amaryllis_bulb():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    soil = PAL["soil"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    fol = PAL["foliage"]
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    darkwood = PAL["darkwood"]

    rng = random.Random(107)

    # 1. Ground contact shadow under soil mound (y=43..46)
    for y in range(41, 47):
        for x in range(4, 28):
            dx = (x - 15.5) / 12.2
            dy = (y - 43.2) / 3.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.76 else pavement[0])

    # 2. Rich 3/4 top-down garden soil mound (x=3..28, y=34..45)
    soil_layer = {}
    for y in range(34, 45):
        for x in range(3, 29):
            # Organic clod modulation around ellipse
            angle = math.atan2(y - 39.2, x - 15.5)
            bump = 0.06 * math.sin(5 * angle + 0.8) + 0.04 * math.cos(7 * angle)
            dx = (x - 15.5) / 12.4
            dy = (y - 39.2) / 4.9
            if dx * dx + dy * dy <= 1.0 + bump:
                # Front depth shading + damp dark furrow where bulb sits
                dist_bulb = math.hypot((x - 15.5) / 7.5, (y - 37.5) / 3.0)
                if dist_bulb < 1.05:
                    col = soil[0] if dist_bulb < 0.82 else soil[1]
                elif y >= 42:
                    col = soil[1] if x > 15 or (x + y) % 2 == 0 else soil[2]
                else:
                    lit = -(x - 15.5) / 13.0 - (y - 38.5) / 6.0 + rng.uniform(-0.12, 0.12)
                    if lit > 0.38:
                        col = soil[4]
                    elif lit > 0.05:
                        col = soil[3]
                    elif lit > -0.28:
                        col = soil[2]
                    else:
                        col = soil[1]
                soil_layer[(x, y)] = col

    # Add a few crisp soil clod highlights on upper-left of soil bed
    for cx, cy in ((6, 37), (8, 36), (7, 39), (10, 41)):
        if (cx, cy) in soil_layer:
            soil_layer[(cx, cy)] = soil[4]
    composite_outlined(img, soil_layer, soil[0])

    # 3. Back arching strap-shaped leaves emerging from bulb collar
    draw_strap_leaf(
        img, (13.5, 29.0), (7.5, 22.8), (2.2, 26.2), 1.35, 1.55, shade_bias=0.05,
        skip_base_fn=lambda x, y: 12 <= x <= 19 and 28 <= y <= 31
    )
    draw_strap_leaf(
        img, (17.5, 29.0), (23.5, 23.0), (29.0, 26.5), 1.35, 1.55, shade_bias=-0.12,
        skip_base_fn=lambda x, y: 12 <= x <= 19 and 28 <= y <= 31
    )

    # 4. Round brown bulb half exposed in the soil (x=9..22, y=27..39)
    bulb_layer = {}
    for y in range(28, 40):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.4
            dy = (y - 34.4) / 5.6
            if dx * dx + dy * dy <= 1.0:
                # Irregular soil line overlapping lower half around y=38..39
                soil_cutoff = 38.6 + 0.7 * math.sin(x * 1.1)
                if y > soil_cutoff:
                    continue
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, dx * dx + dy * dy)))
                light = -0.60 * dx - 0.50 * dy + 0.62 * nz
                # Curved longitudinal papery tunic striations
                meridian = dx / max(0.35, math.sqrt(max(0.12, 1.0 - dy * dy)))
                striation = -0.11 if abs((meridian * 3.2) - round(meridian * 3.2)) < 0.16 else 0.0
                val = light + striation

                if val > 0.55:
                    c = cedar[5]
                elif val > 0.28:
                    c = cedar[4]
                elif val > 0.02:
                    c = cedar[3]
                elif val > -0.22:
                    c = wood[4]
                elif val > -0.45:
                    c = wood[3]
                else:
                    c = wood[2] if y < 37 else wood[1]
                bulb_layer[(x, y)] = c

    # 3/4 elliptical papery tunic neck/crown at top of bulb (x=12..19, y=27..30)
    for x in range(12, 20):
        bulb_layer[(x, 28)] = cedar[5] if x < 15 else (cedar[4] if x < 18 else wood[3])
        bulb_layer[(x, 29)] = darkwood[1] if 13 <= x <= 18 else wood[2]
    bulb_layer[(13, 27)] = straw[4]
    bulb_layer[(14, 27)] = cedar[5]
    bulb_layer[(17, 27)] = cedar[3]
    bulb_layer[(18, 27)] = wood[3]

    composite_outlined(
        img, bulb_layer, wood[0],
        skip_outline_fn=lambda x, y: y >= 39
    )

    # Overlap granular dark soil crumbs across the bulb's buried equator (y=38..40)
    soil_crumbs = [
        (9, 38, soil[0]), (10, 38, soil[1]), (10, 39, soil[2]), (11, 39, soil[0]),
        (12, 39, soil[2]), (13, 39, soil[1]), (14, 40, soil[3]), (15, 39, soil[0]),
        (16, 39, soil[2]), (17, 40, soil[1]), (18, 39, soil[0]), (19, 39, soil[2]),
        (20, 38, soil[1]), (21, 38, soil[0]),
    ]
    for sx, sy, sc in soil_crumbs:
        put(img, sx, sy, sc)

    # 5. Front spreading strap-shaped leaves (sweeping wide left & right without hiding the brown bulb)
    draw_strap_leaf(
        img, (13.0, 29.5), (6.8, 30.8), (1.8, 37.2), 1.45, 1.75, shade_bias=0.14,
        skip_base_fn=lambda x, y: 12 <= x <= 18 and 28 <= y <= 31
    )
    draw_strap_leaf(
        img, (18.0, 29.5), (24.2, 31.0), (29.2, 38.0), 1.45, 1.75, shade_bias=-0.08,
        skip_base_fn=lambda x, y: 13 <= x <= 19 and 28 <= y <= 31
    )

    # 6. Thick cylindrical stalk rising straight from the center of the bulb collar (x=13..18, y=12..29)
    for y in range(12, 30):
        put(img, 13, y, fol[0])
        put(img, 14, y, fol[6] if y < 18 else fol[5])
        put(img, 15, y, fol[4])
        put(img, 16, y, fol[3] if y < 22 else fol[2])
        if y >= 25:
            put(img, 17, y, fol[1])
            put(img, 18, y, fol[0])
        else:
            put(img, 17, y, fol[0])
    # Blend stalk base cleanly into dark bulb collar pocket
    hline(img, 14, 17, 29, fol[2])
    put(img, 14, 29, fol[4])
    hline(img, 13, 18, 30, wood[1])

    # Dry papery tan spathe bracts & green floral ovaries atop the stalk (y=9..14)
    bracts = [
        (13, 13, straw[4]), (14, 13, cedar[5]), (13, 12, cedar[5]), (12, 11, straw[4]),
        (17, 13, cedar[3]), (18, 12, cedar[4]), (18, 13, wood[3]),
    ]
    for bx, by, bc in bracts:
        put(img, bx, by, bc)
    put(img, 11, 11, wood[1])
    put(img, 19, 12, wood[1])

    # Left & right green floral ovaries branching opposite ways
    for ox, oy, oc in [
        (11, 10, fol[4]), (12, 10, fol[5]), (13, 10, fol[4]),
        (11, 11, fol[3]), (12, 11, fol[3]), (13, 11, fol[2]),
        (18, 9, fol[4]), (19, 9, fol[4]), (20, 9, fol[3]),
        (18, 10, fol[2]), (19, 10, fol[2]), (20, 10, fol[1]),
    ]:
        put(img, ox, oy, oc)
    hline(img, 11, 13, 9, fol[0])
    hline(img, 18, 20, 8, fol[0])
    hline(img, 18, 20, 11, fol[0])

    # 7. RIGHT Scarlet Trumpet Bloom (faces EAST / RIGHT, x=17..30, y=1..17)
    right_bloom = {}
    # Narrow ribbed trumpet funnel tube (x=19..23, y=7..12) flaring out right (x=22..29, y=2..16)
    for x in range(19, 30):
        if x <= 22:
            t = (x - 19) / 3.0
            y_hi = int(round(8.2 - 2.0 * t))
            y_lo = int(round(11.2 + 1.5 * t))
        else:
            t = (x - 22) / 7.0
            # Wide recurved trumpet bell mouth on the right
            flare = math.sin(min(1.0, t * 1.15) * (math.pi / 2))
            y_hi = int(round(6.2 - 4.5 * flare + (1.2 if x >= 28 else 0.0)))
            y_lo = int(round(12.7 + 3.6 * flare - (1.4 if x >= 29 else 0.0)))

        for y in range(y_hi, y_lo + 1):
            # Scalloped petal notches on right bell rim
            if x == 29 and y in (3, 4, 8, 9, 10, 15, 16):
                continue
            if x == 28 and y in (2, 16):
                continue

            yc = 0.5 * (y_hi + y_lo)
            half_h = max(1.5, 0.5 * (y_lo - y_hi))
            vy = (y - yc) / half_h

            # Deep crimson right-facing inner trumpet throat (x=25..28, y=7..12)
            if 25 <= x <= 28 and 7 <= y <= 12 and abs(y - 9.5) <= 2.3 - 0.3 * abs(x - 26.5):
                c = maple[0] if x <= 26 else (red[0] if y >= 9 else red[1])
            else:
                # Top-left lit scarlet trumpet cone & recurved petals
                if vy < -0.52:
                    c = red[5] if x <= 26 else red[4]
                elif vy < -0.12:
                    c = red[4] if x <= 27 else red[3]
                elif vy < 0.30:
                    c = red[3] if x <= 26 else red[2]
                elif vy < 0.68:
                    c = red[2] if x <= 25 else red[1]
                else:
                    c = maple[1]
            right_bloom[(x, y)] = c

    # Ruffled upper recurved petal highlight ridge on right bloom
    for rx, ry in ((23, 3), (24, 2), (25, 2), (26, 3), (24, 6), (25, 6)):
        if (rx, ry) in right_bloom:
            right_bloom[(rx, ry)] = red[5]

    composite_outlined(
        img, right_bloom, maple[0],
        skip_outline_fn=lambda x, y: x <= 19 and 8 <= y <= 11
    )

    # Right bloom golden-anthered stamens curving out to the right (x=26..30, y=8..11)
    put(img, 26, 9, red[4])
    put(img, 27, 8, pink[4])
    put(img, 28, 8, pink[4])
    put(img, 29, 8, yellow[5])
    put(img, 29, 7, yellow[4])

    put(img, 27, 10, red[4])
    put(img, 28, 10, pink[4])
    put(img, 29, 10, yellow[4])
    put(img, 30, 10, yellow[5])

    put(img, 27, 11, red[3])
    put(img, 28, 12, yellow[4])

    # 8. LEFT Scarlet Trumpet Bloom (faces WEST / LEFT, x=1..13, y=2..18)
    left_bloom = {}
    for x in range(2, 13):
        if x >= 10:
            # Narrow funnel neck meeting left ovary at x=12
            t = (12 - x) / 3.0
            y_hi = int(round(9.2 - 1.8 * t))
            y_lo = int(round(12.2 + 1.5 * t))
        else:
            t = (10 - x) / 8.0
            flare = math.sin(min(1.0, t * 1.15) * (math.pi / 2))
            y_hi = int(round(7.4 - 4.8 * flare + (1.3 if x <= 3 else 0.0)))
            y_lo = int(round(13.7 + 3.8 * flare - (1.4 if x <= 2 else 0.0)))

        for y in range(y_hi, y_lo + 1):
            if x == 2 and y in (3, 4, 9, 10, 16, 17):
                continue
            if x == 3 and y in (2, 17):
                continue

            yc = 0.5 * (y_hi + y_lo)
            half_h = max(1.5, 0.5 * (y_lo - y_hi))
            vy = (y - yc) / half_h

            # Open front-left velvety scarlet throat (x=3..7, y=8..13)
            in_throat = 3 <= x <= 7 and 8 <= y <= 13 and abs(y - 10.5) <= 2.5 - 0.35 * abs(x - 5.2)
            # Overlapping front-side recurved petal rim at x=7..9 gives 3D bell depth
            on_front_petal_rim = (x == 7 and 8 <= y <= 13) or (x == 8 and 7 <= y <= 14)

            if on_front_petal_rim:
                c = red[5] if y <= 9 else (red[4] if y <= 12 else red[3])
            elif in_throat:
                if x == 6 and y == 10:
                    c = straw[4]  # Tiny pale star-throat center typical of amaryllis
                elif x >= 5:
                    c = maple[0]
                else:
                    c = red[0] if y >= 10 else red[1]
            else:
                if vy < -0.45:
                    c = red[5] if x <= 8 else red[4]
                elif vy < -0.05:
                    c = red[4]
                elif vy < 0.35:
                    c = red[3]
                elif vy < 0.70:
                    c = red[2]
                else:
                    c = red[1] if x <= 6 else maple[1]
            left_bloom[(x, y)] = c

    # Extra sculptural petal highlights on top-left dorsal hood
    for lx, ly in ((5, 3), (6, 3), (7, 4), (4, 4), (3, 6)):
        if (lx, ly) in left_bloom:
            left_bloom[(lx, ly)] = red[5]

    composite_outlined(
        img, left_bloom, maple[0],
        skip_outline_fn=lambda x, y: x >= 12 and 9 <= y <= 12
    )

    # Left bloom curved stamens & bright golden pollen anthers sweeping out left (x=1..6, y=8..12)
    put(img, 5, 10, red[4])
    put(img, 4, 9, pink[4])
    put(img, 3, 9, pink[4])
    put(img, 2, 8, yellow[5])
    put(img, 2, 9, yellow[4])

    put(img, 5, 11, red[4])
    put(img, 4, 11, pink[4])
    put(img, 3, 11, pink[4])
    put(img, 2, 11, yellow[4])
    put(img, 1, 10, yellow[5])

    put(img, 4, 12, red[3])
    put(img, 3, 13, yellow[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-strawberry-picking-sled", (48, 32), make_strawberry_picking_sled),
        ("fa-rhubarb-pie-safe", (32, 32), make_rhubarb_pie_safe),
        ("fa-red-amaryllis-bulb", (32, 48), make_red_amaryllis_bulb),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()