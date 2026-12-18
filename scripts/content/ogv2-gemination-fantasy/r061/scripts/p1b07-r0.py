import math
import os
import pathlib
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_split_log_cradle() -> Image.Image:
    """32x32 px: A hollowed half log rests on two curved rockers, with bark along
    the sides and a cream wool mattress set below the scooped rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    fw = PAL["floorwood"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadows under rear and front rockers
    hline(img, 5, 26, 15, ink[1])
    hline(img, 7, 24, 16, ink[0])
    hline(img, 7, 24, 29, ink[1])
    hline(img, 9, 22, 30, ink[0])
    px(img, 8, 30, ink[1])
    px(img, 23, 30, ink[1])

    # 2. Rear curved rocker protruding at left (x=2..6) and right (x=25..29)
    rear_left = [
        (2, 10, 12, [fw[0], fw[5], fw[0]]),
        (3, 9, 13, [fw[0], fw[5], fw[4], fw[2], fw[0]]),
        (4, 10, 14, [fw[0], fw[5], fw[3], fw[2], fw[0]]),
        (5, 11, 15, [fw[0], fw[4], fw[3], fw[1], fw[0]]),
        (6, 12, 15, [fw[0], fw[3], fw[2], fw[0]]),
    ]
    for x, y0, y1, cols in rear_left:
        for i, y in enumerate(range(y0, y1 + 1)):
            px(img, x, y, cols[i])

    rear_right = [
        (29, 10, 12, [fw[0], fw[4], fw[0]]),
        (28, 9, 13, [fw[0], fw[4], fw[3], fw[1], fw[0]]),
        (27, 10, 14, [fw[0], fw[4], fw[2], fw[1], fw[0]]),
        (26, 11, 15, [fw[0], fw[3], fw[2], fw[1], fw[0]]),
        (25, 12, 15, [fw[0], fw[2], fw[1], fw[0]]),
    ]
    for x, y0, y1, cols in rear_right:
        for i, y in enumerate(range(y0, y1 + 1)):
            px(img, x, y, cols[i])

    # 3. Back arch, bark flanks, split-wood top rims, and hollowed interior walls (y=3..15)
    hline(img, 9, 22, 3, dw[0])
    px(img, 7, 4, dw[0])
    px(img, 8, 4, dw[0])
    hline(img, 9, 15, 4, dw[3])
    hline(img, 16, 22, 4, dw[2])
    px(img, 23, 4, dw[0])
    px(img, 24, 4, dw[0])

    # y=5: split-wood back rim inside bark shell
    px(img, 6, 5, dw[0])
    px(img, 7, 5, dw[4])
    hline(img, 8, 14, 5, cd[6])
    hline(img, 15, 20, 5, cd[5])
    hline(img, 21, 23, 5, cd[4])
    px(img, 24, 5, dw[2])
    px(img, 25, 5, dw[0])

    # y=6..15: side bark, scooped side split-wood rims, and inner carved walls
    for y in range(6, 16):
        px(img, 5, y, dw[0])
        px(img, 26, y, dw[0])

        # Left rough bark along side (top-left lit)
        lb1 = dw[4] if y in (6, 7, 10, 11, 14) else dw[3]
        lb2 = dw[2] if y in (8, 12) else dw[4]
        px(img, 6, y, lb1)
        px(img, 7, y, lb2)

        # Right rough bark along side (shaded)
        rb1 = dw[3] if y in (7, 11) else dw[2]
        rb2 = dw[1] if y in (8, 9, 13, 14) else dw[2]
        px(img, 24, y, rb1)
        px(img, 25, y, rb2)

        # Side split-wood rims: wider at back/front ends (y=6..7, 14..15), scooped in middle (y=8..13)
        if y in (6, 7, 14, 15):
            px(img, 7, y, cd[6])
            px(img, 8, y, cd[5])
            px(img, 23, y, cd[4])
            px(img, 24, y, cd[3])
        else:
            px(img, 8, y, cd[5])
            px(img, 23, y, cd[4])

    # Inner carved back wall dropping down 2px to set mattress below rim
    hline(img, 9, 15, 6, cd[3])
    hline(img, 16, 22, 6, cd[2])
    px(img, 12, 6, cd[2])
    px(img, 19, 6, cd[1])

    hline(img, 9, 15, 7, cd[2])
    hline(img, 16, 22, 7, cd[1])

    # Inner side walls: left wall faces away from top-left light (darker), right wall faces light (brighter)
    for y in range(8, 16):
        px(img, 9, y, cd[2] if y in (9, 13) else cd[1])
        px(img, 22, y, cd[3] if y in (10, 14) else cd[4])

    # 4. Cream wool mattress nestled deep inside hollow (x=10..21, y=8..15)
    # Plump wool pillow at top (y=8..10)
    px(img, 10, 8, cr[1])
    hline(img, 11, 16, 8, cr[6])
    hline(img, 17, 20, 8, cr[5])
    px(img, 21, 8, cr[1])

    px(img, 10, 9, cr[2])
    hline(img, 11, 15, 9, cr[6])
    hline(img, 16, 19, 9, cr[5])
    px(img, 20, 9, cr[4])
    px(img, 21, 9, cr[2])

    px(img, 10, 10, cr[1])
    hline(img, 11, 15, 10, cr[3])
    hline(img, 16, 20, 10, cr[2])
    px(img, 21, 10, cr[1])

    # Quilted cream wool mattress body (y=11..15)
    for y in range(11, 16):
        for x in range(10, 22):
            if x == 10:
                c = cr[2]
            elif x == 21:
                c = cr[1]
            elif y <= 12:
                c = cr[6] if x <= 15 else (cr[5] if x <= 18 else cr[4])
            elif y <= 14:
                c = cr[5] if x <= 15 else (cr[4] if x <= 19 else cr[3])
            else:
                c = cr[3] if x <= 16 else cr[2]
            px(img, x, y, c)

    # Tufted wool dimples
    px(img, 13, 12, cr[3])
    px(img, 14, 12, cr[6])
    px(img, 18, 12, cr[2])
    px(img, 17, 12, cr[6])

    # 5. Front semicircular half-log wall with deeply scooped U-rim (y=14..24)
    def rim_top(x: int) -> int:
        if x in (5, 6, 7, 8, 23, 24, 25, 26):
            return 14
        if x in (9, 10, 21, 22):
            return 15
        return 16

    semi_bounds = {
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (11, 20),
        24: (13, 18),
    }

    # Tucked dark crease separating mattress from scooped front rim
    for x in range(10, 22):
        ry = rim_top(x)
        px(img, x, ry - 1, cr[1] if x <= 15 else cr[0])

    for y in range(14, 25):
        x_min, x_max = semi_bounds[y]
        for x in range(x_min, x_max + 1):
            ry = rim_top(x)
            if y < ry:
                continue
            # Outer 1px bark outline of semicircle
            next_bounds = semi_bounds.get(y + 1, (99, -1))
            is_outer_outline = (
                x == x_min
                or x == x_max
                or y == 24
                or x < next_bounds[0]
                or x > next_bounds[1]
            )
            if is_outer_outline:
                px(img, x, y, dw[0])
                continue

            # Thick rough bark rind around sides and bottom of half-cylinder
            dist_edge = min(x - x_min, x_max - x)
            is_bark_rind = dist_edge <= 1 or y >= 23 or (y == 22 and dist_edge <= 2)
            if is_bark_rind:
                if x < 16:
                    c = dw[4] if (x + y) % 3 == 0 else dw[3]
                else:
                    c = dw[2] if (x + y) % 2 == 0 else dw[1]
                px(img, x, y, c)
                continue

            # Scooped split-wood top rim bevel
            if y == ry and 7 <= x <= 24:
                c = cd[6] if x <= 13 else (cd[5] if x <= 19 else cd[4])
                px(img, x, y, c)
                continue

            # Concentric end-grain growth rings around split pith at (15.5, 16.5)
            dx = (x - 15.5) * 0.85
            dy = y - 16.5
            r = math.hypot(dx, dy)
            if r < 1.4:
                c = cd[1]
            elif int(round(r)) % 2 == 0:
                c = cd[4] if x < 16 else cd[3]
            else:
                c = cd[3] if x < 16 else cd[2]
            px(img, x, y, c)

    # 6. Front curved rocker sweeping across x=2..29, y=19..29
    rocker_spans = {
        2: (20, 22),
        3: (19, 23),
        4: (20, 24),
        5: (21, 25),
        6: (22, 26),
        7: (23, 27),
        8: (23, 27),
        9: (23, 28),
        10: (24, 28),
        11: (24, 28),
        12: (25, 29),
        13: (25, 29),
        14: (25, 29),
        15: (25, 29),
    }
    for x in range(16, 30):
        rocker_spans[x] = rocker_spans[31 - x]

    for x in range(2, 30):
        y0, y1 = rocker_spans[x]
        is_left = x < 16
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or x in (2, 29):
                # Keep seamless dark wood/bark crease where log rests on rocker
                if 11 <= x <= 20 and y == y0:
                    px(img, x, y, dw[0])
                else:
                    px(img, x, y, fw[0])
            elif y == y0 + 1:
                px(img, x, y, fw[5] if is_left else fw[4])
            elif y == y0 + 2:
                px(img, x, y, fw[4] if is_left else fw[3])
            else:
                px(img, x, y, fw[2] if is_left else fw[1])

    # Carved scroll highlights on upturned front rocker tips + saddle cleats
    px(img, 3, 20, fw[5])
    px(img, 3, 21, fw[4])
    px(img, 28, 20, fw[4])
    px(img, 28, 21, fw[3])

    # Cradle saddle wedges hugging the half-log flanks
    px(img, 8, 22, fw[0])
    px(img, 9, 22, fw[4])
    px(img, 9, 23, fw[5])
    px(img, 23, 22, fw[0])
    px(img, 22, 22, fw[3])
    px(img, 22, 23, fw[3])

    return img


def draw_birch_tinder_cones() -> Image.Image:
    """32x16 px: Three stout cones of white birch bark lie in a shallow cedar tray,
    with their hollow mouths forward and broad dark curls marking the rims."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cd = PAL["cedar"]
    wh = PAL["white"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under tray
    hline(img, 3, 28, 15, ink[0])
    px(img, 2, 15, ink[1])
    px(img, 29, 15, ink[1])
    px(img, 1, 14, ink[1])
    px(img, 30, 14, ink[1])

    # 2. Shallow cedar tray (x=1..30, y=2..14)
    hline(img, 2, 29, 2, cd[0])
    vline(img, 1, 3, 13, cd[0])
    vline(img, 30, 3, 13, cd[0])
    hline(img, 2, 29, 14, cd[0])

    # Back rim top face & inner back wall
    for x in range(2, 30):
        px(img, x, 3, cd[6] if x <= 11 else (cd[5] if x <= 22 else cd[4]))
    for x in range(3, 29):
        px(img, x, 4, cd[2] if x <= 16 else cd[1])

    # Left & right rim top faces
    for y in range(3, 12):
        px(img, 2, y, cd[6] if y <= 7 else cd[5])
        px(img, 29, y, cd[4] if y <= 8 else cd[3])

    # Tray floor interior (x=3..28, y=5..10) with plank grain & cone contact shadows
    for y in range(5, 11):
        for x in range(3, 29):
            if x in (10, 11, 12, 19, 20, 21) or y >= 9:
                c = cd[1] if (x + y) % 2 == 0 else cd[0]
            else:
                c = cd[3] if (y == 6 and x % 5 != 0) else cd[2]
            px(img, x, y, c)

    # Front rim top thickness (y=11) & shallow 2px cedar front wall (y=12..13)
    for x in range(2, 30):
        px(img, x, 11, cd[6] if x <= 10 else (cd[5] if x <= 21 else cd[4]))

        # Upper front plank row (y=12) with corner box-joint pegs
        if x in (2, 3):
            px(img, x, 12, cd[2])
        elif x in (28, 29):
            px(img, x, 12, cd[1])
        else:
            c12 = cd[4] if x <= 13 else (cd[3] if x <= 23 else cd[2])
            if x in (6, 7, 8):
                c12 = cd[5]
            px(img, x, 12, c12)

        # Lower front plank row (y=13)
        if x in (2, 3):
            px(img, x, 13, cd[3])
        elif x in (28, 29):
            px(img, x, 13, cd[1])
        else:
            c13 = cd[2] if x <= 16 else cd[1]
            if x in (11, 12, 13):
                c13 = cd[3]
            px(img, x, 13, c13)

    # 3. Three stout white birch bark cones (x0 = 3, 12, 21), each 8px wide at mouth
    cone_origins = [3, 12, 21]
    for idx, x0 in enumerate(cone_origins):
        # Tapered cone dorsal body sloping forward from y=1 apex to y=4 shoulders
        # y=1: 2px apex tip poking 1px above back rim
        px(img, x0 + 3, 1, wh[0])
        px(img, x0 + 4, 1, wh[0])

        # y=2: 4px tapered cone back
        px(img, x0 + 2, 2, wh[0])
        px(img, x0 + 3, 2, wh[6])
        px(img, x0 + 4, 2, wh[4])
        px(img, x0 + 5, 2, wh[0])

        # y=3: 6px widening white birch barrel with dark birch lenticel dash
        px(img, x0 + 1, 3, wh[0])
        px(img, x0 + 2, 3, wh[6])
        px(img, x0 + 3, 3, wh[5])
        px(img, x0 + 4, 3, dw[2])
        px(img, x0 + 5, 3, wh[3])
        px(img, x0 + 6, 3, wh[0])

        # y=4: 6px shoulder shaded slightly right behind the flared front mouth rim
        px(img, x0 + 1, 4, wh[0])
        px(img, x0 + 2, 4, wh[5])
        px(img, x0 + 3, 4, dw[2] if idx == 1 else wh[5])
        px(img, x0 + 4, 4, wh[4])
        px(img, x0 + 5, 4, dw[2] if idx != 1 else wh[3])
        px(img, x0 + 6, 4, wh[0])

        # Base white birch mouth oval (dx=0..7, y=5..11) before applying hollow & dark bark curls
        hline(img, x0 + 2, x0 + 5, 5, wh[0])
        px(img, x0 + 1, 5, wh[0])
        px(img, x0 + 6, 5, wh[0])

        for y in range(6, 10):
            px(img, x0 + 0, y, wh[0])
            px(img, x0 + 1, y, wh[6] if y <= 8 else wh[5])
            px(img, x0 + 6, y, wh[4] if y <= 7 else wh[3])
            px(img, x0 + 7, y, wh[0])

        # Top & bottom white rim lips
        hline(img, x0 + 2, x0 + 4, 6, wh[6])
        px(img, x0 + 5, 6, wh[5])
        px(img, x0 + 1, 10, wh[0])
        hline(img, x0 + 2, x0 + 4, 10, wh[4])
        px(img, x0 + 5, 10, wh[3])
        px(img, x0 + 6, 10, wh[0])
        hline(img, x0 + 2, x0 + 5, 11, wh[0])

        # Deep rounded forward-facing hollow mouth (dx=2..5, y=7..9)
        hline(img, x0 + 2, x0 + 5, 7, dw[0])
        hline(img, x0 + 2, x0 + 4, 8, dw[0])
        px(img, x0 + 5, 8, dw[1])
        px(img, x0 + 2, 9, wh[2])
        px(img, x0 + 3, 9, wd[1])
        px(img, x0 + 4, 9, wd[1])
        px(img, x0 + 5, 9, wd[2])

        # Broad dark reddish-brown inner-bark curls marking the overlapping mouth rims
        if idx == 0:
            # Cone 1: broad dark curl spiraling down the right & bottom-right rim
            px(img, x0 + 4, 5, wd[0])
            px(img, x0 + 5, 5, wd[3])
            px(img, x0 + 6, 5, wd[0])
            px(img, x0 + 5, 6, wd[5])
            px(img, x0 + 6, 6, wd[4])
            px(img, x0 + 7, 6, wd[0])
            for y in (7, 8, 9):
                px(img, x0 + 6, y, wd[4] if y <= 8 else wd[3])
                px(img, x0 + 7, y, wd[0])
            px(img, x0 + 5, 9, wd[2])
            px(img, x0 + 3, 10, wd[3])
            px(img, x0 + 4, 10, wd[4])
            px(img, x0 + 5, 10, wd[3])
            px(img, x0 + 6, 10, wd[0])
            hline(img, x0 + 3, x0 + 5, 11, wd[0])

        elif idx == 1:
            # Cone 2: broad dark curl sweeping over top-left & left rim flap
            px(img, x0 + 1, 5, wd[0])
            px(img, x0 + 2, 5, wd[4])
            px(img, x0 + 3, 5, wd[3])
            px(img, x0 + 4, 5, wd[0])
            px(img, x0 + 0, 6, wd[0])
            px(img, x0 + 1, 6, wd[5])
            px(img, x0 + 2, 6, wd[4])
            px(img, x0 + 3, 6, wd[3])
            for y in (7, 8, 9):
                px(img, x0 + 0, y, wd[0])
                px(img, x0 + 1, y, wd[4] if y <= 8 else wd[3])
            px(img, x0 + 2, 9, wd[2])
            px(img, x0 + 1, 10, wd[0])
            px(img, x0 + 2, 10, wd[3])
            px(img, x0 + 3, 10, wd[2])
            px(img, x0 + 2, 11, wd[0])
            px(img, x0 + 3, 11, wd[0])

        else:
            # Cone 3: broad dark curl flaring across top-right & lower-right scroll
            px(img, x0 + 3, 5, wd[0])
            px(img, x0 + 4, 5, wd[4])
            px(img, x0 + 5, 5, wd[3])
            px(img, x0 + 6, 5, wd[0])
            px(img, x0 + 4, 6, wd[4])
            px(img, x0 + 5, 6, wd[5])
            px(img, x0 + 6, 6, wd[3])
            px(img, x0 + 7, 6, wd[0])
            for y in (7, 8, 9):
                px(img, x0 + 6, y, wd[4] if y == 7 else wd[3])
                px(img, x0 + 7, y, wd[0])
            px(img, x0 + 5, 9, wd[2])
            px(img, x0 + 4, 10, wd[3])
            px(img, x0 + 5, 10, wd[2])
            px(img, x0 + 6, 10, wd[0])
            px(img, x0 + 4, 11, wd[0])
            px(img, x0 + 5, 11, wd[0])

    return img


def draw_paddle_quilt_frame() -> Image.Image:
    """48x32 px: A red-and-cream patchwork quilt stretches across a low sloping
    frame, with two broad paddle blades projecting beyond the near corners."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    rd = PAL["red"]
    cr = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadows under rear posts, front legs, and low hovering paddle tips
    hline(img, 2, 5, 16, ink[0])
    px(img, 2, 16, ink[1])
    hline(img, 42, 45, 16, ink[0])
    px(img, 45, 16, ink[1])

    hline(img, 11, 14, 26, ink[0])
    px(img, 10, 26, ink[1])
    px(img, 15, 26, ink[1])
    hline(img, 33, 36, 26, ink[0])
    px(img, 32, 26, ink[1])
    px(img, 37, 26, ink[1])

    hline(img, 3, 7, 30, ink[0])
    px(img, 2, 30, ink[1])
    px(img, 8, 30, ink[1])
    hline(img, 40, 44, 30, ink[0])
    px(img, 39, 30, ink[1])
    px(img, 45, 30, ink[1])

    # 2. Taller rear trestle posts on outer flanks (showing low downward slope toward front)
    for y in range(4, 15):
        px(img, 3, y, wd[0])
        px(img, 4, y, wd[5] if y <= 9 else wd[4])
        px(img, 43, y, wd[3] if y <= 9 else wd[2])
        px(img, 44, y, wd[0])
    hline(img, 3, 4, 15, wd[0])
    hline(img, 43, 44, 15, wd[0])

    # 3. Back wooden crossbar (y=2..3) & paddle T-grip butts at back corners (y=1..2)
    hline(img, 5, 8, 1, cd[0])
    px(img, 5, 2, cd[0])
    px(img, 6, 2, cd[6])
    px(img, 7, 2, cd[5])
    px(img, 8, 2, cd[0])

    hline(img, 39, 42, 1, cd[0])
    px(img, 39, 2, cd[0])
    px(img, 40, 2, cd[5])
    px(img, 41, 2, cd[4])
    px(img, 42, 2, cd[0])

    hline(img, 8, 39, 2, wd[0])
    for x in range(8, 40):
        px(img, x, 3, wd[6] if x <= 19 else (wd[5] if x <= 30 else wd[4]))

    # 4. Left & right side rails (canoe paddle shafts sloping forward, y=3..17)
    for y in range(3, 18):
        # Left shaft (x=5..7)
        px(img, 5, y, cd[0])
        px(img, 6, y, cd[6] if y <= 10 else cd[5])
        px(img, 7, y, cd[4] if y <= 11 else cd[3])

        # Right shaft (x=40..42)
        px(img, 40, y, cd[5] if y <= 10 else cd[4])
        px(img, 41, y, cd[3] if y <= 11 else cd[2])
        px(img, 42, y, cd[0])

    # Taut lacing channels at x=8 and x=39 (y=4..15) binding quilt to side shafts
    for y in range(4, 16):
        is_tie = y in (5, 8, 11, 14)
        px(img, 8, y, cr[5] if is_tie else wd[0])
        px(img, 39, y, cr[4] if is_tie else wd[0])

    # 5. Stretched red-and-cream patchwork quilt (x=9..38, y=4..15 -> 5x3 blocks of 6x4 px)
    for r in range(3):
        for c in range(5):
            bx = 9 + c * 6
            by = 4 + r * 4
            is_red_block = (c + r) % 2 == 0
            # Global top-left to bottom-right lighting bias
            bright_zone = (c + r) <= 2
            dark_zone = (c + r) >= 4

            for dy in range(4):
                for dx in range(6):
                    x = bx + dx
                    y = by + dy
                    if is_red_block:
                        if dx == 5 or dy == 3:
                            col = rd[1] if not bright_zone else rd[2]
                        elif dx == 0 and dy == 0 and not dark_zone:
                            col = rd[4]
                        else:
                            col = rd[3] if not dark_zone else rd[2]
                    else:
                        if dx == 5 or dy == 3:
                            col = cr[3] if not dark_zone else cr[2]
                        elif dx <= 1 and dy <= 1 and not dark_zone:
                            col = cr[6]
                        else:
                            col = cr[5] if not dark_zone else cr[4]
                    px(img, x, y, col)

            # Traditional lodge patchwork piecing inside blocks (stars, diamonds & nine-patch insets)
            if (c, r) == (2, 1):
                # Center cream block: bold red lodge diamond star
                px(img, bx + 2, by + 1, rd[4])
                px(img, bx + 3, by + 1, rd[3])
                px(img, bx + 2, by + 2, rd[3])
                px(img, bx + 3, by + 2, rd[2])
                px(img, bx + 1, by + 1, rd[3])
                px(img, bx + 4, by + 2, rd[2])
                px(img, bx + 2, by + 0, rd[3])
                px(img, bx + 3, by + 3, rd[1])
            elif (c, r) in ((1, 1), (3, 1), (2, 0), (2, 2)):
                # Cardinal red blocks: crisp 2x2 cream diamond inset
                px(img, bx + 2, by + 1, cr[6])
                px(img, bx + 3, by + 1, cr[5])
                px(img, bx + 2, by + 2, cr[5])
                px(img, bx + 3, by + 2, cr[4])
            elif (c, r) in ((1, 0), (3, 0), (1, 2), (3, 2)):
                # Diagonal cream blocks: 2x2 red four-patch center
                px(img, bx + 2, by + 1, rd[3])
                px(img, bx + 3, by + 1, rd[3])
                px(img, bx + 2, by + 2, rd[2])
                px(img, bx + 3, by + 2, rd[1])
            elif (c, r) in ((0, 1), (4, 1)):
                # Side cream blocks: red hourglass chevron
                px(img, bx + 2, by + 1, rd[3])
                px(img, bx + 3, by + 2, rd[2])
            else:
                # Outer corner red blocks: diagonal half-square cream corner triangle
                cx_in = bx + (4 if c == 0 else 1)
                cy_in = by + (2 if r == 0 else 1)
                px(img, cx_in, cy_in, cr[5])

    # Crisp dark quilt binding seam against back and front wooden rails
    for x in range(9, 39):
        top_c = img.getpixel((x, 4))
        if top_c in rd:
            px(img, x, 4, rd[1])
        else:
            px(img, x, 4, cr[2])

    # 6. Front wooden crossbeam (y=16..19, x=8..39)
    for x in range(8, 40):
        is_tie = x in (11, 17, 23, 29, 35)
        if is_tie:
            px(img, x, 16, cr[5])
        else:
            px(img, x, 16, wd[6] if x <= 18 else (wd[5] if x <= 30 else wd[4]))
        px(img, x, 17, wd[4] if x <= 19 else (wd[3] if x <= 31 else wd[2]))
        px(img, x, 18, wd[2] if x <= 22 else wd[1])
        px(img, x, 19, wd[0])

    # 7. Low inset front trestle legs (x=11..14 and x=33..36, y=20..25) & stretcher rail (y=22..24)
    for y in range(20, 25):
        px(img, 11, y, wd[0])
        px(img, 12, y, wd[5] if y <= 22 else wd[4])
        px(img, 13, y, wd[3] if y <= 22 else wd[2])
        px(img, 14, y, wd[0])

        px(img, 33, y, wd[0])
        px(img, 34, y, wd[4] if y <= 22 else wd[3])
        px(img, 35, y, wd[2] if y <= 22 else wd[1])
        px(img, 36, y, wd[0])

    hline(img, 11, 14, 25, wd[0])
    hline(img, 33, 36, 25, wd[0])

    # Low horizontal stretcher rail joining the short front legs (x=14..33, y=22..24)
    hline(img, 14, 33, 22, wd[0])
    for x in range(14, 34):
        px(img, x, 23, wd[4] if x <= 23 else wd[3])
    hline(img, 14, 33, 24, wd[0])

    # 8. Near-corner rawhide lashings & two broad canoe paddle blades projecting forward (y=16..29)
    # Left corner lashing (x=5..7, y=16..17)
    px(img, 5, 16, dw[0])
    px(img, 6, 16, dw[3])
    px(img, 7, 16, dw[2])
    px(img, 5, 17, dw[0])
    px(img, 6, 17, dw[2])
    px(img, 7, 17, dw[0])

    # Right corner lashing (x=40..42, y=16..17)
    px(img, 40, 16, dw[0])
    px(img, 41, 16, dw[3])
    px(img, 42, 16, dw[0])
    px(img, 40, 17, dw[0])
    px(img, 41, 17, dw[1])
    px(img, 42, 17, dw[0])

    # Left broad paddle blade (centered on spine x=5, flaring to 9px wide x=1..9 across y=18..29)
    # y=18: narrow throat emerging past near-left corner
    row18_l = [cd[0], cd[5], cd[6], cd[4], cd[0]]
    for i, c in enumerate(row18_l):
        px(img, 3 + i, 18, c)

    # y=19: flaring paddle shoulders (7px wide, x=2..8)
    row19_l = [cd[0], cd[5], cd[6], cd[6], cd[3], cd[4], cd[0]]
    for i, c in enumerate(row19_l):
        px(img, 2 + i, 19, c)

    # y=20..26: broad 9px cambered blade with crisp central longitudinal ridge at x=5
    for y in range(20, 27):
        upper = y <= 23
        row_l = [
            cd[0],
            cd[5] if upper else cd[4],
            cd[6] if upper else cd[5],
            cd[5] if upper else cd[4],
            cd[6] if y <= 24 else cd[5],  # central spine crest
            cd[3] if upper else cd[2],    # spine drop shadow
            cd[4] if upper else cd[3],
            cd[2] if upper else cd[1],
            cd[0],
        ]
        for i, c in enumerate(row_l):
            px(img, 1 + i, y, c)

    # y=27..29: rounded beavertail tip
    row27_l = [cd[0], cd[5], cd[5], cd[4], cd[3], cd[2], cd[0]]
    for i, c in enumerate(row27_l):
        px(img, 2 + i, 27, c)
    row28_l = [cd[0], cd[4], cd[3], cd[2], cd[0]]
    for i, c in enumerate(row28_l):
        px(img, 3 + i, 28, c)
    hline(img, 4, 6, 29, cd[0])

    # Right broad paddle blade (centered on spine x=42, flaring to 9px wide x=38..46 across y=18..29)
    row18_r = [cd[0], cd[5], cd[5], cd[3], cd[0]]
    for i, c in enumerate(row18_r):
        px(img, 40 + i, 18, c)

    row19_r = [cd[0], cd[4], cd[5], cd[5], cd[2], cd[3], cd[0]]
    for i, c in enumerate(row19_r):
        px(img, 39 + i, 19, c)

    for y in range(20, 27):
        upper = y <= 23
        row_r = [
            cd[0],
            cd[4] if upper else cd[3],
            cd[5] if upper else cd[4],
            cd[4] if upper else cd[3],
            cd[5] if y <= 24 else cd[4],  # central spine crest
            cd[2] if upper else cd[1],    # spine drop shadow
            cd[3] if upper else cd[2],
            cd[2] if upper else cd[1],
            cd[0],
        ]
        for i, c in enumerate(row_r):
            px(img, 38 + i, y, c)

    row27_r = [cd[0], cd[4], cd[4], cd[3], cd[2], cd[1], cd[0]]
    for i, c in enumerate(row27_r):
        px(img, 39 + i, 27, c)
    row28_r = [cd[0], cd[3], cd[2], cd[1], cd[0]]
    for i, c in enumerate(row28_r):
        px(img, 40 + i, 28, c)
    hline(img, 41, 43, 29, cd[0])

    return img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-log-cradle", (32, 32), draw_split_log_cradle()),
        ("fa-lodge-birch-tinder-cones", (32, 16), draw_birch_tinder_cones()),
        ("fa-lodge-paddle-quilt-frame", (48, 32), draw_paddle_quilt_frame()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()