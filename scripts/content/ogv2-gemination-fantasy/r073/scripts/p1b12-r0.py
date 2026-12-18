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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for shades in PAL.values() for rgba in shades
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(img.height):
        for x in range(img.width):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def draw_boarding_basket() -> Image.Image:
    """32x32 wicker boarding basket on flat oak base, tall curved back, blue canvas seat, low cutaway front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the flat oak base
    hline(img, 5, 28, 29, C("pavement", 0))
    hline(img, 7, 26, 29, C("ink", 0))
    hline(img, 8, 26, 30, C("pavement", 0))
    vline(img, 29, 25, 28, C("pavement", 0))

    # 2. Flat oak base (3/4 top deck y=21..25 + front plank thickness y=26..28)
    hline(img, 4, 27, 21, C("wood", 0))
    for y in range(22, 26):
        px(img, 3, y, C("wood", 0))
        px(img, 28, y, C("wood", 0))
        for x in range(4, 28):
            if y == 25:
                shade = 6 if x < 12 else (5 if x < 21 else 4)
            else:
                shade = 5 if x < 11 else (4 if x < 21 else 3)
            px(img, x, y, C("wood", shade))

    # Subtle oak deck grain and plank seams
    hline(img, 4, 7, 22, C("wood", 6))
    hline(img, 5, 8, 24, C("wood", 6))
    for seam_x in (9, 15, 22):
        vline(img, seam_x, 22, 25, C("wood", 2))

    # Front thickness of oak base
    for y in (26, 27):
        px(img, 3, y, C("wood", 0))
        px(img, 28, y, C("wood", 0))
        for x in range(4, 28):
            if y == 26:
                shade = 4 if x < 12 else (3 if x < 21 else 2)
            else:
                shade = 3 if x < 12 else (2 if x < 21 else 1)
            px(img, x, y, C("wood", shade))
        for seam_x in (9, 15, 22):
            px(img, seam_x, y, C("wood", 1 if seam_x < 22 else 0))

    hline(img, 4, 27, 28, C("wood", 0))

    # Small iron corner brackets on front left and front right of oak base
    px(img, 4, 25, C("steel", 5))
    px(img, 5, 25, C("steel", 4))
    px(img, 4, 26, C("steel", 3))
    px(img, 5, 26, C("steel", 2))
    px(img, 4, 27, C("steel", 1))
    px(img, 5, 27, C("steel", 0))

    px(img, 26, 25, C("steel", 3))
    px(img, 27, 25, C("steel", 2))
    px(img, 26, 26, C("steel", 2))
    px(img, 27, 26, C("steel", 1))
    px(img, 26, 27, C("steel", 0))
    px(img, 27, 27, C("steel", 0))

    # 3. Tall curved wicker back & basket shell silhouette
    spans: dict[int, tuple[int, int]] = {
        2: (11, 20),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
    }
    for y in range(6, 19):
        spans[y] = (5, 26)
    for y in range(19, 26):
        spans[y] = (6, 25)

    mask = {(x, y) for y, (xl, xr) in spans.items() for x in range(xl, xr + 1)}

    # Base woven fill + material outline (straw[0])
    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge or y == 25:
            px(img, x, y, C("straw", 0))
        else:
            checker = (x + y) % 2 == 0
            if x <= 11:
                col = C("straw", 4) if checker else C("cedar", 4)
            elif x <= 19:
                col = C("straw", 3) if checker else C("straw", 2)
            else:
                col = C("straw", 2) if checker else C("straw", 1)
            px(img, x, y, col)

    # Top braided rim & curved hood top plane (y=3..6)
    for y in range(3, 6):
        xl, xr = spans[y]
        for x in range(xl + 1, xr):
            braid = (x + y) % 2 == 0
            if x <= 14:
                col = C("straw", 5) if braid else C("straw", 4)
            elif x <= 20:
                col = C("straw", 4) if braid else C("straw", 3)
            else:
                col = C("straw", 3) if braid else C("straw", 2)
            px(img, x, y, col)

    # Concave interior backrest (y=6..13, x=8..23): inner left shaded, inner right catches top-left light
    hline(img, 10, 21, 6, C("straw", 0))
    px(img, 8, 7, C("straw", 0))
    px(img, 9, 7, C("straw", 0))
    px(img, 22, 7, C("straw", 0))
    px(img, 23, 7, C("straw", 0))

    for y in range(7, 14):
        for x in range(8, 24):
            if y == 7 and x in (8, 9, 22, 23):
                continue
            weave = (x + y) % 2 == 0
            if y in (9, 12):
                # Horizontal structural rattan ribs inside backrest
                if x <= 12:
                    col = C("straw", 1)
                elif x <= 18:
                    col = C("cedar", 2)
                else:
                    col = C("straw", 2)
            else:
                if x <= 11:
                    col = C("straw", 1) if weave else C("cedar", 2)
                elif x <= 16:
                    col = C("straw", 2) if weave else C("cedar", 3)
                elif x <= 21:
                    col = C("straw", 3) if weave else C("cedar", 4)
                else:
                    col = C("straw", 2) if weave else C("straw", 1)
            px(img, x, y, col)

    # 4. Plump blue canvas seat cushion (3/4 top plane y=13..18 + front cutaway lip y=19..20)
    hline(img, 9, 22, 13, C("blue", 0))
    draw.rectangle([8, 14, 23, 18], fill=C("blue", 3))
    for y in range(14, 19):
        for x in range(8, 24):
            if y == 14:
                shade = 2 if (x <= 9 or x >= 22) else 3
            elif y in (15, 16, 17):
                if 10 <= x <= 15 and y in (15, 16):
                    shade = 5
                elif 9 <= x <= 18:
                    shade = 4
                elif x <= 21:
                    shade = 3
                else:
                    shade = 2
            else:  # y == 18 front piped welt of seat top
                shade = 4 if x <= 15 else (3 if x <= 20 else 2)
            px(img, x, y, C("blue", shade))

    # Tufted canvas dimples on the seat top
    px(img, 12, 16, C("blue", 1))
    px(img, 13, 16, C("blue", 5))
    px(img, 18, 16, C("blue", 1))
    px(img, 19, 16, C("blue", 4))

    # Front cushion thickness visible through the low cutaway front
    for x in range(10, 22):
        px(img, x, 19, C("blue", 2 if x <= 15 else 1))
        px(img, x, 20, C("blue", 0))

    # 5. Sweeping wicker side rims & low cutaway front apron framing the blue seat
    # Left side arm sweeping down into cutaway (y=6..19)
    for y in range(6, 20):
        if y <= 13:
            px(img, 5, y, C("straw", 0))
            px(img, 6, y, C("straw", 5 if y % 2 == 0 else 4))
            px(img, 7, y, C("straw", 3 if y % 2 == 0 else 2))
        elif y <= 16:
            px(img, 5, y, C("straw", 0))
            px(img, 6, y, C("straw", 4 if y % 2 == 0 else 3))
            px(img, 7, y, C("straw", 5 if y % 2 == 1 else 4))
            px(img, 8, y, C("straw", 0))
        elif y <= 18:
            px(img, 5, y, C("straw", 0))
            px(img, 6, y, C("straw", 4 if (6 + y) % 2 == 0 else 3))
            px(img, 7, y, C("cedar", 4) if (7 + y) % 2 == 0 else C("straw", 3))
            px(img, 8, y, C("straw", 5 if y % 2 == 0 else 4))
            px(img, 9, y, C("straw", 0))
        else:  # y == 19
            px(img, 6, y, C("straw", 0))
            px(img, 7, y, C("straw", 4))
            px(img, 8, y, C("cedar", 3))
            px(img, 9, y, C("straw", 4))
            px(img, 10, y, C("straw", 0))

    # Right side arm sweeping down into cutaway (y=6..19)
    for y in range(6, 20):
        if y <= 13:
            px(img, 24, y, C("straw", 4 if y % 2 == 0 else 3))
            px(img, 25, y, C("straw", 2 if y % 2 == 0 else 1))
            px(img, 26, y, C("straw", 0))
        elif y <= 16:
            px(img, 23, y, C("straw", 0))
            px(img, 24, y, C("straw", 3 if y % 2 == 1 else 2))
            px(img, 25, y, C("straw", 2 if y % 2 == 0 else 1))
            px(img, 26, y, C("straw", 0))
        elif y <= 18:
            px(img, 22, y, C("straw", 0))
            px(img, 23, y, C("straw", 3 if y % 2 == 0 else 2))
            px(img, 24, y, C("straw", 2 if (24 + y) % 2 == 0 else 1))
            px(img, 25, y, C("straw", 1))
            px(img, 26, y, C("straw", 0))
        else:  # y == 19
            px(img, 21, y, C("straw", 0))
            px(img, 22, y, C("straw", 3))
            px(img, 23, y, C("straw", 2))
            px(img, 24, y, C("straw", 1))
            px(img, 25, y, C("straw", 0))

    # Low cutaway front braided sill (y=20) and woven lower front apron (y=21..24)
    for x in range(7, 25):
        if 10 <= x <= 21:
            # Braided cutaway lip right under the blue seat
            braid = x % 2 == 0
            if x <= 15:
                px(img, x, 20, C("straw", 4 if braid else 3))
            else:
                px(img, x, 20, C("straw", 3 if braid else 2))
        else:
            weave = (x + 20) % 2 == 0
            px(img, x, 20, C("straw", 4 if weave else 3) if x < 10 else C("straw", 2 if weave else 1))

    for y in range(21, 24):
        for x in range(7, 25):
            weave = (x + y) % 2 == 0
            if x <= 11:
                col = C("straw", 4) if weave else C("cedar", 3)
            elif x <= 18:
                col = C("straw", 3) if weave else C("straw", 2)
            else:
                col = C("straw", 2) if weave else C("straw", 1)
            px(img, x, y, col)

    # Braided bottom binding band (y=24) above straw[0] base seam (y=25)
    for x in range(7, 25):
        braid = x % 2 == 0
        if x <= 12:
            px(img, x, 24, C("straw", 3 if braid else 4))
        elif x <= 19:
            px(img, x, 24, C("straw", 2 if braid else 3))
        else:
            px(img, x, 24, C("straw", 1 if braid else 2))
    hline(img, 6, 25, 25, C("straw", 0))

    return img


def draw_sailcloth_tub() -> Image.Image:
    """32x32 low oval tub sewn from ochre sailcloth holding three thick rolls of navy bedding, bowed front rope handle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the oval tub
    fill_ellipse(img, 15.8, 27.6, 12.0, 2.7, C("pavement", 0))
    fill_ellipse(img, 15.8, 27.5, 9.6, 1.9, C("ink", 0))

    # 2. Back half of low ochre sailcloth tub rim & shaded interior opening
    fill_ellipse(img, 15.5, 14.2, 13.6, 6.0, C("yellow", 0))
    for y in range(8, 20):
        for x in range(2, 30):
            dx = (x - 15.5) / 12.6
            dy = (y - 14.2) / 5.1
            if dx * dx + dy * dy <= 1.0:
                if x <= 13:
                    px(img, x, y, C("yellow", 5 if y <= 11 else 4))
                elif x <= 22:
                    px(img, x, y, C("yellow", 3))
                else:
                    px(img, x, y, C("yellow", 2))
    fill_ellipse(img, 15.5, 14.6, 11.4, 4.3, C("yellow", 0))
    fill_ellipse(img, 15.5, 15.0, 10.6, 3.7, C("yellow", 1))

    # 3. Three thick rolls of navy bedding packed side-by-side inside the tub
    # Each roll is 8px wide: barrel arching from back-top + twine cinch + crisp 8x7 coiled spiral end
    spiral_template = [
        [None, 0, 0, 0, 0, 0, 0, None],
        [0, 3, 5, 5, 4, 3, 2, 0],
        [0, 4, 1, 0, 0, 4, 2, 0],
        [0, 4, 0, 5, 4, 0, 2, 0],
        [0, 3, 3, 4, 0, 3, 1, 0],
        [0, 2, 3, 3, 2, 2, 1, 0],
        [None, 0, 0, 0, 0, 0, 0, None],
    ]

    rolls = [
        (4, 5, 11, False),   # Left roll: x=4..11, top y=5, spiral top y=11
        (12, 4, 10, False),  # Center roll: x=12..19, top y=4, spiral top y=10
        (20, 5, 11, True),   # Right roll: x=20..27, top y=5, spiral top y=11 (slightly shaded right)
    ]

    for x0, y_top, y_sp, is_right in rolls:
        # Rounded top outline of cylindrical roll
        hline(img, x0 + 1, x0 + 6, y_top, C("navy", 0))
        for y in range(y_top + 1, 20):
            px(img, x0, y, C("navy", 0))
            px(img, x0 + 7, y, C("navy", 0))
            for dx in range(1, 7):
                if dx == 1:
                    s = 4 if (y <= y_top + 3 and not is_right) else 3
                elif dx == 2:
                    s = 5 if (y <= y_top + 4 and not is_right) else 4
                elif dx == 3:
                    s = 4 if not is_right else (4 if y <= y_top + 3 else 3)
                elif dx == 4:
                    s = 3
                elif dx == 5:
                    s = 2
                else:
                    s = 1
                px(img, x0 + dx, y, C("navy", s))

        # Twine tie strap cinching the middle of each cylindrical roll
        y_tie = y_top + 3
        tie_shades = [3, 5, 4, 3, 2, 1] if not is_right else [2, 4, 3, 2, 1, 0]
        for i, ts in enumerate(tie_shades):
            px(img, x0 + 1 + i, y_tie, C("cream", ts))
        # Subtle pinch crease right behind tie
        for dx in range(1, 7):
            cur = img.getpixel((x0 + dx, y_tie - 1))
            if cur == C("navy", 5):
                px(img, x0 + dx, y_tie - 1, C("navy", 4))
            elif cur == C("navy", 4):
                px(img, x0 + dx, y_tie - 1, C("navy", 3))

        # Coiled spiral front face of the rolled navy bedding
        for dy, row in enumerate(spiral_template):
            for dx, val in enumerate(row):
                if val is not None:
                    shade = val
                    if is_right and shade == 5:
                        shade = 4
                    px(img, x0 + dx, y_sp + dy, C("navy", shade))

    # 4. Front wall & rolled front rim of the ochre sailcloth tub
    for x in range(2, 30):
        if x in (2, 29):
            vline(img, x, 13, 21, C("yellow", 0))
            continue

        t = (x - 15.5) / 13.5
        y_rim = int(round(13.8 + 5.2 * math.sqrt(max(0.0, 1.0 - t * t))))
        tb = (x - 15.5) / 13.2
        y_bot = int(round(20.8 + 7.2 * math.sqrt(max(0.0, 1.0 - tb * tb))))

        # Inner rim outline against navy bedding
        px(img, x, y_rim, C("yellow", 0))

        # Thick rolled sailcloth top hem (y_rim + 1) and under-hem seam (y_rim + 2)
        if 5 <= x <= 13:
            hem_shade = 5
        elif x <= 20:
            hem_shade = 4
        elif x <= 25:
            hem_shade = 3
        else:
            hem_shade = 2
        px(img, x, y_rim + 1, C("yellow", hem_shade))
        px(img, x, y_rim + 2, C("yellow", 2 if x <= 15 else 1))

        # Front sailcloth wall shaded left-to-right and top-to-bottom
        for y in range(y_rim + 3, y_bot):
            near_bottom = y >= y_bot - 2
            if x <= 5:
                s = 2 if near_bottom else 3
            elif x <= 13:
                s = 3 if near_bottom else 4
            elif x <= 20:
                s = 2 if near_bottom else 3
            elif x <= 25:
                s = 1 if near_bottom else 2
            else:
                s = 1
            px(img, x, y, C("yellow", s))

        # Bottom ochre outline
        px(img, x, y_bot, C("yellow", 0))

    # Connect side outlines cleanly
    vline(img, 3, 21, 23, C("yellow", 0))
    vline(img, 28, 21, 23, C("yellow", 0))

    # Sewn vertical sailcloth panel seams + bright stitch ticks
    for seam_x, tick_shade in ((9, 5), (22, 3)):
        t = (seam_x - 15.5) / 13.5
        y_r = int(round(13.8 + 5.2 * math.sqrt(max(0.0, 1.0 - t * t))))
        tb = (seam_x - 15.5) / 13.2
        y_b = int(round(20.8 + 7.2 * math.sqrt(max(0.0, 1.0 - tb * tb))))
        for y in range(y_r + 2, y_b):
            px(img, seam_x, y, C("yellow", 1))
            if y % 2 == 0:
                px(img, seam_x - 1, y, C("yellow", tick_shade))

    # 5. Broad rope handle bowed against the front of the tub
    # Grommet hardware patches at left (x=7..8, y=19..20) and right (x=23..24, y=19..20)
    px(img, 7, 19, C("steel", 4))
    px(img, 8, 19, C("steel", 3))
    px(img, 7, 20, C("steel", 1))
    px(img, 8, 20, C("steel", 0))

    px(img, 23, 19, C("steel", 3))
    px(img, 24, 19, C("steel", 2))
    px(img, 23, 20, C("steel", 0))
    px(img, 24, 20, C("steel", 0))

    # Bowed broad 2px twisted hemp rope handle from x=8 to x=23 + cast shadow
    for x in range(8, 24):
        u = (x - 15.5) / 7.5
        y_rope = int(round(24.6 - 4.2 * (u * u)))
        tb = (x - 15.5) / 13.2
        y_bot = int(round(20.8 + 7.2 * math.sqrt(max(0.0, 1.0 - tb * tb))))

        # Drop shadow cast onto the ochre sailcloth directly beneath the bowed rope
        if y_rope + 2 < y_bot:
            px(img, x, y_rope + 2, C("yellow", 0))

        twist = (x % 2) == 0
        if x in (8, 23):
            px(img, x, y_rope, C("cream", 3 if x == 8 else 2))
            px(img, x, y_rope + 1, C("cream", 0))
        elif x <= 17:
            px(img, x, y_rope, C("cream", 6 if twist else 4))
            px(img, x, y_rope + 1, C("cream", 3 if twist else 1))
        else:
            px(img, x, y_rope, C("cream", 4 if twist else 3))
            px(img, x, y_rope + 1, C("cream", 2 if twist else 0))

    return img


def draw_scallop_bellows() -> Image.Image:
    """32x16 scallop-shaped oak boards enclosing blue leather folds, short brass nozzle left, two broad grips on ground right."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Opaque ground contact shadows under nozzle, lower scallop board, and both right grips
    hline(img, 2, 4, 11, C("pavement", 0))
    hline(img, 5, 6, 12, C("pavement", 0))
    hline(img, 8, 22, 14, C("pavement", 0))
    hline(img, 10, 20, 14, C("ink", 0))
    for lx in (10, 11, 14, 15, 18, 19):
        px(img, lx, 15, C("pavement", 0))

    # Ground shadow under back-right grip (y=8) and front-right grip (y=14..15)
    hline(img, 23, 29, 8, C("pavement", 0))
    hline(img, 23, 30, 14, C("pavement", 0))
    hline(img, 24, 28, 14, C("ink", 0))
    hline(img, 24, 29, 15, C("pavement", 0))

    # 2. Lower scallop-shaped oak board (x=7..21, y=12..14)
    # 3 distinct scallop lobes matching the upper board
    for x in range(7, 22):
        is_lobe = x in (9, 10, 11, 13, 14, 15, 16, 18, 19, 20)
        if is_lobe:
            lip_shade = 4 if x <= 11 else (3 if x <= 16 else 2)
            edge_shade = 2 if x <= 16 else 1
            px(img, x, 12, C("wood", lip_shade))
            px(img, x, 13, C("wood", edge_shade))
            px(img, x, 14, C("wood", 0))
        else:
            px(img, x, 12, C("wood", 2 if x <= 12 else 1))
            px(img, x, 13, C("wood", 0))

    # 3. Front-right broad grip resting flat on the ground (x=22..30, y=9..14)
    hline(img, 23, 29, 9, C("wood", 0))
    for x in range(22, 30):
        px(img, x, 10, C("wood", 5 if x <= 27 else 4))
        px(img, x, 11, C("wood", 3 if 25 <= x <= 27 else 4))
        px(img, x, 12, C("wood", 3 if x <= 27 else 2))
        px(img, x, 13, C("wood", 2 if x <= 25 else 1))
        px(img, x, 14, C("wood", 0))
    vline(img, 30, 10, 13, C("wood", 0))
    px(img, 22, 10, C("yellow", 4))  # Brass grip rivet

    # 4. Pleated blue leather accordion folds enclosed between the two oak boards (x=7..21, y=8..11)
    vline(img, 7, 8, 11, C("blue", 0))
    vline(img, 21, 8, 11, C("blue", 0))
    for x in range(8, 21):
        is_notch = x in (12, 17)
        # Upper pleat tuck (visible at upper board notches)
        px(img, x, 8, C("blue", 1 if is_notch else 2))
        # Upper outward accordion pleat ridge
        if is_notch:
            px(img, x, 9, C("blue", 2))
        elif x <= 11:
            px(img, x, 9, C("blue", 5 if x in (9, 10) else 4))
        elif x <= 16:
            px(img, x, 9, C("blue", 4))
        else:
            px(img, x, 9, C("blue", 3))

        # Central recessed accordion fold crease
        px(img, x, 10, C("blue", 0 if (is_notch or x >= 18) else 1))

        # Lower outward accordion pleat ridge
        if is_notch:
            px(img, x, 11, C("blue", 1))
        elif x <= 11:
            px(img, x, 11, C("blue", 4))
        elif x <= 16:
            px(img, x, 11, C("blue", 3))
        else:
            px(img, x, 11, C("blue", 2))

    # 5. Upper scallop-shaped oak board (3/4 top plane y=1..8, x=7..21)
    upper_spans: dict[int, tuple[int, int]] = {
        7: (5, 8),
        8: (4, 8),
        9: (2, 8),
        10: (2, 8),
        11: (2, 8),
        12: (3, 7),   # Scallop notch 1
        13: (1, 8),
        14: (1, 8),
        15: (1, 8),
        16: (1, 8),
        17: (2, 7),   # Scallop notch 2
        18: (1, 8),
        19: (1, 8),
        20: (2, 8),
        21: (3, 7),
    }

    for x, (yt, yb) in upper_spans.items():
        px(img, x, yt, C("wood", 0))
        px(img, x, yb, C("wood", 0))
        # Front board bevel thickness right above the blue leather folds
        if yb - 1 > yt:
            px(img, x, yb - 1, C("wood", 2 if x <= 16 and x != 12 else 1))
        # Broad 3/4 oak top plane
        for y in range(yt + 1, yb - 1):
            if x <= 11:
                shade = 6 if y <= yt + 2 else 5
            elif x == 12:
                shade = 3
            elif x <= 16:
                shade = 6 if y == yt + 1 else (5 if y <= yt + 3 else 4)
            elif x == 17:
                shade = 3
            else:
                shade = 5 if y == yt + 1 else (4 if y <= yt + 3 else 3)
            px(img, x, y, C("wood", shade))

    # Carved radial scallop-shell flute grooves fanning from left neck toward the scallop notches
    for gx, gy in ((8, 6), (9, 5), (10, 5), (11, 4), (12, 4)):
        px(img, gx, gy, C("wood", 3))
    for gx, gy in ((10, 6), (12, 5), (13, 5), (14, 4), (15, 4), (16, 3), (17, 3)):
        px(img, gx, gy, C("wood", 3))

    # 6. Back-right broad grip sloping down to rest on the ground at right (x=22..29, y=2..7)
    for x in range(22, 29):
        yt = 2 if x <= 24 else 3
        yb = 7
        px(img, x, yt, C("wood", 0))
        px(img, x, yb, C("wood", 0))
        px(img, x, yt + 1, C("wood", 5 if x <= 26 else 4))
        for y in range(yt + 2, yb - 1):
            is_groove = 25 <= x <= 27 and y == 5
            px(img, x, y, C("wood", 3 if is_groove else 4))
        px(img, x, yb - 1, C("wood", 2 if x <= 25 else 1))
    vline(img, 29, 4, 6, C("wood", 0))
    px(img, 22, 4, C("yellow", 4))  # Brass grip rivet

    # 7. Short brass nozzle pointing left (x=1..6, y=6..11)
    # Flared brass collar/ferrule at x=5..6
    for x in (5, 6):
        px(img, x, 6, C("yellow", 0))
        px(img, x, 7, C("yellow", 5))
        px(img, x, 8, C("yellow", 4))
        px(img, x, 9, C("yellow", 3))
        px(img, x, 10, C("yellow", 1))
        px(img, x, 11, C("yellow", 0))

    # Tapered brass nozzle barrel at x=2..4
    for x in (2, 3, 4):
        px(img, x, 7, C("yellow", 0))
        px(img, x, 8, C("yellow", 5 if x >= 3 else 4))
        px(img, x, 9, C("yellow", 3 if x >= 3 else 2))
        if x == 4:
            px(img, x, 10, C("yellow", 1))
            px(img, x, 11, C("yellow", 0))
        else:
            px(img, x, 10, C("yellow", 0))

    # Nozzle tip bore at x=1
    px(img, 1, 8, C("yellow", 0))
    px(img, 1, 9, C("yellow", 2))
    px(img, 1, 10, C("yellow", 0))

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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-harbor-boarding-basket", (32, 32), draw_boarding_basket()),
        ("fa-harbor-sailcloth-tub", (32, 32), draw_sailcloth_tub()),
        ("fa-harbor-scallop-bellows", (32, 16), draw_scallop_bellows()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()