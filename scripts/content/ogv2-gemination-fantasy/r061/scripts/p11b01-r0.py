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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def blit_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
    row_x_offsets: list[int] | None = None,
) -> None:
    for dy, row in enumerate(rows):
        ox = row_x_offsets[dy] if row_x_offsets is not None else 0
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, x0 + dx + ox, y0 + dy, cmap[ch])


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_mug_tree() -> Image.Image:
    """
    fa-lodge-mug-tree (32x32):
    A short turned-wood post on a wide round 3/4 wooden base with four short angled
    pegs at staggered heights, each holding a stout cedar-wood banded mug hanging
    by its broad handle, with the front mug tilted forward to show its hollow mouth.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    C = PAL["cedar"]
    S = PAL["steel"]

    mug_cmap = {
        "0": C[0],
        "1": C[1],
        "2": C[2],
        "3": C[3],
        "4": C[4],
        "5": C[5],
        "6": C[6],
        "D": DW[0],
        "d": DW[1],
        "w": DW[2],
        "s": S[0],
        "k": S[1],
        "n": S[2],
        "m": S[3],
        "h": S[4],
        "S": S[5],
    }

    # 1. Soft opaque contact shadow under the round wooden base
    for y in range(25, 31):
        for x in range(4, 28):
            nx = (x - 15.8) / 11.2
            ny = (y - 27.6) / 2.9
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, DW[0])

    # 2. Wide round 3/4 wooden base (turned tabletop disk: top plane + front rim)
    cx, cy_top, cy_bot = 15.5, 25.4, 26.8
    rx, ry = 11.2, 2.95

    # Front rim / thickness of round base
    for y in range(22, 31):
        for x in range(4, 28):
            nx = (x - cx) / rx
            ny_b = (y - cy_bot) / ry
            ny_t = (y - cy_top) / ry
            in_bot = (nx * nx + ny_b * ny_b) <= 1.0
            in_top = (nx * nx + ny_t * ny_t) <= 1.0
            if in_bot and not in_top and y >= 25:
                # Check outer border of rim
                edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
                    nnx = (x + ox - cx) / rx
                    nny = (y + oy - cy_bot) / ry
                    if nnx * nnx + nny * nny > 1.0 and (y + oy) >= 25:
                        edge = True
                        break
                if edge:
                    put(img, x, y, W[0])
                else:
                    if x <= 9:
                        put(img, x, y, W[3])
                    elif x <= 14:
                        put(img, x, y, W[4])
                    elif x <= 19:
                        put(img, x, y, W[2])
                    else:
                        put(img, x, y, W[1])

    # Top plane of round wooden base
    for y in range(22, 30):
        for x in range(4, 28):
            nx = (x - cx) / rx
            ny = (y - cy_top) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                outer = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nnx = (x + ox - cx) / rx
                    nny = (y + oy - cy_top) / ry
                    if nnx * nnx + nny * nny > 1.0:
                        outer = True
                        break
                if outer:
                    if y <= 25:
                        put(img, x, y, W[0])
                    else:
                        # Front bevel highlight separating top plane from front thickness
                        put(img, x, y, W[5] if x <= 15 else W[3])
                else:
                    # Turned concentric grain & top-left lighting
                    ring = math.sqrt(d2)
                    if 0.56 <= ring <= 0.68 and y <= 26:
                        col = W[3] if x > 14 else W[4]
                    elif x <= 14 and y <= 25:
                        col = W[5]
                    elif x <= 18 and y <= 26:
                        col = W[4]
                    else:
                        col = W[3]
                    # Cast shadows from post & low hanging mugs onto base top
                    if (6 <= x <= 10 and 23 <= y <= 25) or (15 <= x <= 23 and 24 <= y <= 26):
                        col = W[2]
                    if 13 <= x <= 18 and 25 <= y <= 26:
                        col = W[1]
                    put(img, x, y, col)

    # Stout upright/slightly gravity-tilted 9x9 mug template
    mug_side_rows = [
        ".0000000.",
        "06DDDd240",
        "056655430",
        "046544320",
        "sm65433ks",
        "04SShmk20",
        "045543210",
        ".0343210.",
        "..00000..",
    ]

    # 3. Upper-Left Peg & Mug 1 (staggered high on left: x=2..10, y=3..11)
    # Short angled peg sticking out up-left from post (14,5) -> (11,3)
    peg1_pts = [
        (11, 2, W[0]), (12, 2, W[0]),
        (11, 3, W[5]), (12, 3, W[5]), (13, 3, W[0]),
        (11, 4, W[0]), (12, 4, W[4]), (13, 4, W[5]), (14, 4, W[5]),
        (12, 5, W[0]), (13, 5, W[3]), (14, 5, W[3]),
        (13, 6, W[0]),
    ]
    for px, py, pcol in peg1_pts:
        put(img, px, py, pcol)

    # Broad handle 1 arching over Peg 1 (leaving peg visible at (12,4))
    handle1_pts = [
        (10, 2, C[0]), (11, 2, C[0]), (12, 2, C[0]),
        (10, 3, C[5]), (11, 3, C[6]), (12, 3, C[5]), (13, 3, C[0]),
        (11, 4, C[4]), (13, 4, C[4]), (14, 4, C[0]),
        (11, 5, C[0]), (12, 5, C[0]), (13, 5, C[4]), (14, 5, C[0]),
        (11, 6, C[0]), (12, 6, C[4]), (13, 6, C[3]), (14, 6, C[0]),
        (10, 7, C[3]), (11, 7, C[3]), (12, 7, C[2]), (13, 7, C[0]),
        (10, 8, C[0]), (11, 8, C[0]), (12, 8, C[0]),
    ]
    for hx, hy, hcol in handle1_pts:
        put(img, hx, hy, hcol)

    # Mug 1 body (bottom swings 1px inward under peg due to gravity)
    blit_grid(img, 1, 3, mug_side_rows, mug_cmap, row_x_offsets=[0, 0, 0, 0, 1, 1, 1, 1, 1])
    # Blend broad handle attachments into mug right side
    put(img, 9, 4, C[4])
    put(img, 10, 4, C[5])
    put(img, 10, 7, C[3])

    # 4. Mid-Upper Right Peg & Mug 2 (staggered 3px lower on right: x=21..29, y=6..14)
    peg2_pts = [
        (19, 5, W[0]), (20, 5, W[0]),
        (18, 6, W[0]), (19, 6, W[5]), (20, 6, W[4]),
        (17, 7, W[4]), (18, 7, W[5]), (19, 7, W[3]), (20, 7, W[0]),
        (17, 8, W[2]), (18, 8, W[2]), (19, 8, W[0]),
        (18, 9, W[0]),
    ]
    for px, py, pcol in peg2_pts:
        put(img, px, py, pcol)

    # Broad handle 2 arching over Peg 2 (leaving peg visible at (19,7))
    handle2_pts = [
        (19, 5, C[0]), (20, 5, C[0]), (21, 5, C[0]),
        (18, 6, C[0]), (19, 6, C[6]), (20, 6, C[5]), (21, 6, C[5]),
        (17, 7, C[0]), (18, 7, C[5]), (20, 7, C[4]),
        (17, 8, C[0]), (18, 8, C[5]), (19, 8, C[0]), (20, 8, C[0]),
        (17, 9, C[0]), (18, 9, C[4]), (19, 9, C[4]), (20, 9, C[0]),
        (18, 10, C[0]), (19, 10, C[3]), (20, 10, C[4]), (21, 10, C[4]),
        (19, 11, C[0]), (20, 11, C[0]), (21, 11, C[0]),
    ]
    for hx, hy, hcol in handle2_pts:
        put(img, hx, hy, hcol)

    # Mug 2 body (bottom swings 1px inward toward left under peg)
    blit_grid(img, 21, 6, mug_side_rows, mug_cmap, row_x_offsets=[1, 1, 1, 1, 0, 0, 0, 0, 0])
    put(img, 21, 7, C[5])
    put(img, 22, 7, C[6])
    put(img, 21, 10, C[4])

    # 5. Short Central Wooden Post + Base Collar + Flat Turned Top Disk (no ball head)
    # Turned base collar anchoring post into center of round base
    collar_rows = [
        (24, [W[0], W[4], W[5], W[3], W[2], W[0]]),
        (25, [W[0], W[5], W[5], W[4], W[2], W[0]]),
        (26, [None, W[0], W[1], W[1], W[0], None]),
    ]
    for cy, cols in collar_rows:
        for idx, col in enumerate(cols):
            if col is not None:
                put(img, 13 + idx, cy, col)

    # Vertical post shaft (x=14..17, y=4..24)
    for y in range(4, 25):
        put(img, 14, y, W[0])
        put(img, 15, y, W[5] if y < 18 else W[4])
        put(img, 16, y, W[3] if y < 18 else W[2])
        put(img, 17, y, W[0])

    # Smooth wooden junctions where back/side pegs enter the post
    put(img, 14, 4, W[5])
    put(img, 14, 5, W[3])
    put(img, 17, 7, W[4])
    put(img, 17, 8, W[2])

    # Flat beveled circular wooden cap on top of post (x=13..18, y=2..4)
    cap_pts = [
        (14, 2, W[0]), (15, 2, W[0]), (16, 2, W[0]), (17, 2, W[0]),
        (13, 3, W[0]), (14, 3, W[6]), (15, 3, W[6]), (16, 3, W[5]), (17, 3, W[5]), (18, 3, W[0]),
        (13, 4, W[0]), (14, 4, W[4]), (15, 4, W[5]), (16, 4, W[3]), (17, 4, W[2]), (18, 4, W[0]),
    ]
    for px, py, pcol in cap_pts:
        put(img, px, py, pcol)

    # 6. Mid-Lower Left Peg & Mug 3 (staggered lower on left: x=1..10, y=13..21)
    peg3_pts = [
        (11, 11, W[0]), (12, 11, W[0]),
        (11, 12, W[5]), (12, 12, W[5]), (13, 12, W[0]),
        (11, 13, W[0]), (12, 13, W[4]), (13, 13, W[5]), (14, 13, W[5]),
        (12, 14, W[0]), (13, 14, W[3]), (14, 14, W[3]),
        (13, 15, W[0]),
    ]
    for px, py, pcol in peg3_pts:
        put(img, px, py, pcol)

    handle3_pts = [
        (10, 11, C[0]), (11, 11, C[0]), (12, 11, C[0]),
        (10, 12, C[5]), (11, 12, C[6]), (12, 12, C[5]), (13, 12, C[0]),
        (11, 13, C[4]), (13, 13, C[4]), (14, 13, C[0]),
        (11, 14, C[0]), (12, 14, C[0]), (13, 14, C[4]), (14, 14, C[0]),
        (11, 15, C[0]), (12, 15, C[4]), (13, 15, C[3]), (14, 15, C[0]),
        (10, 16, C[3]), (11, 16, C[3]), (12, 16, C[2]), (13, 16, C[0]),
        (10, 17, C[0]), (11, 17, C[0]), (12, 17, C[0]),
    ]
    for hx, hy, hcol in handle3_pts:
        put(img, hx, hy, hcol)

    blit_grid(img, 1, 13, mug_side_rows, mug_cmap, row_x_offsets=[0, 0, 0, 0, 1, 1, 1, 1, 1])
    put(img, 9, 14, C[4])
    put(img, 10, 14, C[5])
    put(img, 10, 17, C[3])

    # 7. Lower-Front Peg & Tilted Mug 4 (tilted forward showing its wide hollow mouth)
    # Broad handle 4 + Front Peg 4 seated inside handle arch in front of post
    front_handle_and_peg = [
        # Handle top outer outline
        (16, 11, C[0]), (17, 11, C[0]), (18, 11, C[0]),
        # Broad wooden strap handle arch
        (15, 12, C[0]), (16, 12, C[6]), (17, 12, C[6]), (18, 12, C[5]), (19, 12, C[0]),
        # Handle sides + bright front wooden peg tip (17..18, 13..14) inside loop
        (15, 13, C[0]), (16, 13, C[5]), (17, 13, W[6]), (18, 13, W[5]), (19, 13, C[4]), (20, 13, C[0]),
        (15, 14, C[0]), (16, 14, C[5]), (17, 14, W[4]), (18, 14, W[2]), (19, 14, C[4]), (20, 14, C[0]),
        (15, 15, C[0]), (16, 15, C[5]), (17, 15, W[0]), (18, 15, C[3]), (19, 15, C[3]), (20, 15, C[0]),
    ]
    for hx, hy, hcol in front_handle_and_peg:
        put(img, hx, hy, hcol)

    # Stout front mug tilted ~40 deg toward viewer: wide open hollow mouth + foreshortened belly
    mug_front_tilted_rows = [
        "..000000..",
        ".06655430.",
        "065DDDd240",
        "054DDdw230",
        "055dww2330",
        "0465544320",
        "smSShmk11s",
        ".03443210.",
        "..000000..",
    ]
    blit_grid(img, 14, 16, mug_front_tilted_rows, mug_cmap)
    # Connect broad handle cleanly into upper rim of tilted front mug
    put(img, 16, 16, C[5])
    put(img, 19, 16, C[4])

    return img


def draw_birch_tinder_cones() -> Image.Image:
    """
    fa-lodge-birch-tinder-cones (32x16):
    3/4 top-down angled side view of a small bundle of three rolled white birch bark
    tinder tubes with black horizontal lenticel marks and warm cinnamon inner-bark
    spiral curls, lying side-by-side and bound around the middle with tied straw twine.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    WH = PAL["white"]
    CD = PAL["cedar"]
    ST = PAL["straw"]
    IK = PAL["ink"]
    CN = PAL["concrete"]

    def y_shift(x: int) -> int:
        if x < 11:
            return 1
        if x < 21:
            return 0
        return -1

    # 1. Soft opaque contact shadow on ground underneath the bundle
    for x in range(4, 27):
        ys = 13 + y_shift(x)
        col = IK[1] if 6 <= x <= 23 else CN[0]
        put(img, x, ys, col)
        if 13 <= x <= 17 and ys + 1 < 15:
            put(img, x, ys + 1, CN[0])

    # 2. Tube 1 (Back rolled birch bark tube: x=6..29, base y=2..6)
    for x in range(7, 29):
        sy = y_shift(x)
        y0 = 2 + sy
        put(img, x, y0, WH[0])
        put(img, x, y0 + 1, WH[6] if x < 22 else WH[5])
        put(img, x, y0 + 2, WH[5] if x < 22 else WH[4])
        put(img, x, y0 + 3, WH[4])
        put(img, x, y0 + 4, WH[0])

    # Back tube right rounded papery cap (x=28..29, sy=-1 -> y=1..5)
    put(img, 28, 1, WH[0])
    put(img, 28, 2, WH[5])
    put(img, 28, 3, CD[4])  # tiny inner bark curl peek
    put(img, 28, 4, WH[3])
    put(img, 28, 5, WH[0])
    for ry in (2, 3, 4):
        put(img, 29, ry, WH[0])

    # Back tube left rolled spiral end (x=5..7, sy=+1 -> y=3..7)
    put(img, 5, 4, WH[0])
    put(img, 5, 5, WH[0])
    put(img, 5, 6, WH[0])
    put(img, 6, 3, WH[0])
    put(img, 6, 4, CD[5])
    put(img, 6, 5, CD[2])
    put(img, 6, 6, CD[4])
    put(img, 6, 7, WH[0])
    put(img, 7, 4, WH[6])
    put(img, 7, 5, CD[4])

    # 3. Tube 2 (Middle rolled birch bark tube lying side-by-side: x=4..28, base y=4..9)
    for x in range(5, 28):
        sy = y_shift(x)
        y0 = 4 + sy
        # Crevice separation line between back tube and middle tube
        put(img, x, y0, WH[0] if (x <= 7 or x >= 26) else WH[1])
        put(img, x, y0 + 1, WH[6] if x < 21 else WH[5])
        put(img, x, y0 + 2, WH[5])
        put(img, x, y0 + 3, WH[4])
        put(img, x, y0 + 4, WH[3])
        put(img, x, y0 + 5, WH[0])

    # Middle tube right cap (x=27..28, sy=-1 -> y=3..8)
    put(img, 27, 3, WH[0])
    put(img, 27, 4, WH[5])
    put(img, 27, 5, WH[4])
    put(img, 27, 6, CD[4])
    put(img, 27, 7, WH[2])
    put(img, 27, 8, WH[0])
    for ry in (4, 5, 6, 7):
        put(img, 28, ry, WH[0])

    # Middle tube left rolled spiral end (x=3..5, sy=+1 -> y=5..10)
    for ly in (6, 7, 8, 9):
        put(img, 3, ly, WH[0])
    put(img, 4, 5, WH[0])
    put(img, 4, 6, WH[5])
    put(img, 4, 7, CD[5])
    put(img, 4, 8, CD[1])  # tight rolled inner bark center
    put(img, 4, 9, CD[4])
    put(img, 4, 10, WH[0])
    put(img, 5, 5, WH[0])
    put(img, 5, 6, WH[6])
    put(img, 5, 7, CD[3])
    put(img, 5, 8, CD[5])
    put(img, 5, 9, WH[4])

    # 4. Tube 3 (Front rolled birch bark tube: x=2..27, base y=7..12)
    for x in range(4, 27):
        sy = y_shift(x)
        y0 = 7 + sy
        # Crevice separation line between middle tube and front tube
        put(img, x, y0, WH[0] if (x <= 6 or x >= 25) else WH[1])
        put(img, x, y0 + 1, WH[6] if x < 20 else WH[5])
        put(img, x, y0 + 2, WH[5] if x < 19 else WH[4])
        put(img, x, y0 + 3, WH[3])
        put(img, x, y0 + 4, WH[2] if x < 19 else WH[1])
        put(img, x, y0 + 5, WH[0])

    # Curled outer birch bark seam / overlap flap along front face of Tube 3
    for x in (8, 9, 10, 11, 19, 20, 21, 22):
        sy = y_shift(x)
        put(img, x, 7 + sy + 3, CD[5] if x < 14 else CD[4])
        put(img, x, 7 + sy + 4, WH[1])

    # Front tube right rounded cap (x=26..27, sy=-1 -> y=6..11)
    put(img, 26, 6, WH[0])
    put(img, 26, 7, WH[5])
    put(img, 26, 8, WH[4])
    put(img, 26, 9, CD[4])
    put(img, 26, 10, WH[1])
    put(img, 26, 11, WH[0])
    for ry in (7, 8, 9, 10):
        put(img, 27, ry, WH[0])

    # Front tube left rolled spiral end (x=2..5, sy=+1 -> y=8..13)
    for ly in (9, 10, 11, 12):
        put(img, 2, ly, WH[0])
    put(img, 3, 8, WH[0])
    put(img, 3, 9, WH[6])
    put(img, 3, 10, CD[5])
    put(img, 3, 11, CD[0])  # 1px spiral curl tuck
    put(img, 3, 12, CD[4])
    put(img, 3, 13, WH[0])
    put(img, 4, 8, WH[0])
    put(img, 4, 9, WH[6])
    put(img, 4, 10, CD[3])
    put(img, 4, 11, CD[5])
    put(img, 4, 12, WH[3])
    put(img, 4, 13, WH[0])

    # Step outline connectors where y_shift changes at x=11 and x=21
    put(img, 10, 2, WH[0])
    put(img, 20, 1, WH[0])
    put(img, 11, 13, WH[0])
    put(img, 21, 12, WH[0])

    # 5. Characteristic black horizontal birch-bark lenticel dashes (staggered, never eye-like)
    lenticels = [
        # Back tube
        (9, 4, IK[1]), (10, 4, IK[0]), (11, 4, CN[1]),
        (22, 2, CN[1]), (23, 2, IK[0]), (24, 2, IK[1]),
        # Middle tube
        (7, 7, IK[0]), (8, 7, IK[2]),
        (11, 6, CN[1]), (12, 6, IK[1]),
        (19, 5, IK[1]), (20, 5, IK[0]),
        (24, 5, IK[1]), (25, 5, CN[1]),
        # Front tube
        (6, 10, IK[1]), (7, 10, IK[0]), (8, 10, CN[1]),
        (11, 9, IK[0]), (12, 9, IK[2]),
        (18, 9, CN[1]), (19, 9, IK[0]), (20, 9, IK[1]),
        (23, 7, IK[1]), (24, 7, IK[0]),
    ]
    for lx, ly, lcol in lenticels:
        put(img, lx, ly, lcol)

    # 6. Subtle bark pinch/occlusion shadow adjacent to twine binding
    pinch_pts = [
        (15, 3, WH[3]), (18, 3, WH[3]),
        (14, 5, WH[3]), (17, 5, WH[3]), (14, 6, WH[2]), (17, 6, WH[3]),
        (13, 8, WH[3]), (16, 9, WH[2]), (13, 10, WH[2]), (16, 10, WH[2]),
        (13, 11, WH[1]), (16, 11, WH[1]),
    ]
    for px, py, pcol in pinch_pts:
        put(img, px, py, pcol)

    # 7. Double-wrapped straw twine binding + front-top knot & loose tails
    twine_pts = [
        # Top edge over back tube
        (16, 2, ST[0]), (17, 2, ST[0]),
        (16, 3, ST[5]), (17, 3, ST[4]),
        # Across middle tube top plane
        (15, 4, ST[5]), (16, 4, ST[4]), (17, 4, ST[2]),
        (15, 5, ST[5]), (16, 5, ST[4]),
        (15, 6, ST[4]), (16, 6, ST[3]),
        # Tied knot + short loose twine tails at front-top crease
        (12, 6, ST[3]), (13, 6, ST[4]),
        (14, 7, ST[5]), (15, 7, ST[4]), (16, 7, ST[2]),
        (14, 8, ST[4]), (15, 8, ST[3]), (16, 8, ST[1]), (17, 8, ST[3]),
        (17, 9, ST[2]),
        # Down front face of Tube 3
        (14, 9, ST[4]), (15, 9, ST[3]),
        (14, 10, ST[3]), (15, 10, ST[2]),
        (14, 11, ST[2]), (15, 11, ST[1]),
        (14, 12, ST[0]), (15, 12, ST[0]),
    ]
    for tx, ty, tcol in twine_pts:
        put(img, tx, ty, tcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-mug-tree", (32, 32), draw_mug_tree()),
        ("fa-lodge-birch-tinder-cones", (32, 16), draw_birch_tinder_cones()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()