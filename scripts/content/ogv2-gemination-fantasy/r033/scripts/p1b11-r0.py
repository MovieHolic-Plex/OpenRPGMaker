import math
import os
from pathlib import Path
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def draw_soil_mound(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    pocket_x0: int,
    pocket_x1: int,
    pocket_y0: int,
    pocket_y1: int,
) -> None:
    soil = PAL["soil"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the soil base
    for y in range(int(cy), img.height):
        for x in range(img.width):
            dx = (x - cx) / (rx + 0.6)
            dy = (y - (cy + 1.1)) / (ry + 0.35)
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, ink[0] if d > 0.72 or y >= int(cy + ry) else soil[0])

    # Main 3/4 oval soil mound with outline
    inside = set()
    for y in range(img.height):
        for x in range(img.width):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        is_edge = any(
            (x + ox, y + oy) not in inside
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, soil[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -0.55 * nx - 0.65 * ny + 0.25
        # Subtle deterministic soil clod texture
        clod = ((x * 7 + y * 13) % 5 - 2) * 0.06
        v = light + clod
        if v > 0.52:
            col = soil[4]
        elif v > 0.22:
            col = soil[3]
        elif v > -0.12:
            col = soil[2]
        else:
            col = soil[1]
        put(img, x, y, col)

    # Dark recessed planting pocket around the plant base
    for y in range(pocket_y0, pocket_y1 + 1):
        for x in range(pocket_x0, pocket_x1 + 1):
            if (x, y) in inside:
                put(img, x, y, soil[0] if y == pocket_y0 + 1 else soil[1])


def draw_ruffle_tuft(
    img: Image.Image,
    cx: int,
    cy: int,
    bright: int = 0,
) -> None:
    """Draws a crinkly, serrated dark-green celery leaflet cluster."""
    fol = PAL["foliage"]
    grn = PAL["green"]

    # Serrated 7x5 notched celery leaf mask:
    # 'o' = dark outline/crevice, 'd' = deep shadow, 'm' = dark leaf body,
    # 'l' = mid-lit ruffle, 'h' = top-left tooth highlight
    pattern = [
        " .o.o. ",
        "ohlo.lo",
        "ohlmlmo",
        ".omdmdo",
        " .ooo. ",
    ]
    c_out = fol[0]
    c_deep = fol[1]
    c_mid = fol[2] if bright >= 0 else grn[1]
    c_lit = fol[3] if bright <= 0 else fol[4]
    c_hi = fol[4] if bright <= 0 else fol[5]

    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch == " " or ch == ".":
                continue
            px = cx - 3 + dx
            py = cy - 2 + dy
            if ch == "o":
                put(img, px, py, c_out)
            elif ch == "d":
                put(img, px, py, c_deep)
            elif ch == "m":
                put(img, px, py, c_mid)
            elif ch == "l":
                put(img, px, py, c_lit)
            elif ch == "h":
                put(img, px, py, c_hi)


def draw_celery_stalk(
    img: Image.Image,
    x_bot: float,
    y_bot: int,
    x_top: float,
    y_top: int,
    w_bot: float,
    w_top: float,
    shade_bias: int,
    outer_left: bool = False,
    outer_right: bool = False,
) -> None:
    moss = PAL["moss"]
    mid = PAL["midori"]
    straw = PAL["straw"]

    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span_y  # 0 at top, 1 at soil root
        # Slight organic outward bow
        curve = math.sin(t * math.pi) * (0.45 if x_top > x_bot else -0.45 if x_top < x_bot else 0.0)
        cx = x_top + (x_bot - x_top) * (t ** 0.9) + curve
        w = w_top + (w_bot - w_top) * t
        x0 = int(round(cx - w * 0.5))
        x1 = int(round(cx + w * 0.5))
        width = max(2, x1 - x0 + 1)

        for i, x in enumerate(range(x0, x1 + 1)):
            if i == 0:
                put(img, x, y, moss[0] if outer_left else moss[1])
                continue
            if i == width - 1:
                put(img, x, y, moss[0] if outer_right else moss[1])
                continue

            # Longitudinal upright ribs across the stalk interior
            blanched = t > 0.72
            if shade_bias > 0:
                # Sunlit top-left/front stalks
                if i == 1:
                    col = straw[5] if blanched else mid[7]
                elif i == 2:
                    col = moss[4] if blanched else moss[3]
                elif i == 3:
                    col = straw[4] if blanched else moss[5]
                else:
                    col = moss[3] if blanched else moss[2]
            elif shade_bias == 0:
                # Mid-lit stalks
                if i == 1:
                    col = mid[7] if blanched else moss[5]
                elif i == 2:
                    col = moss[3] if blanched else mid[5]
                elif i == 3:
                    col = moss[4]
                else:
                    col = moss[2]
            else:
                # Recessed / right-shaded stalks
                if i == 1:
                    col = moss[5] if blanched else moss[4]
                elif i == 2:
                    col = moss[2]
                elif i == 3:
                    col = moss[3]
                else:
                    col = moss[1]

            # Shadow directly beneath the dark ruffled crown at stalk top
            if y <= y_top + 1:
                col = moss[2] if shade_bias >= 0 else moss[1]
            put(img, x, y, col)


def make_prize_celery() -> Image.Image:
    """fa-garden-prize-celery: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    fol = PAL["foliage"]
    moss = PAL["moss"]

    # 1. 3/4 oval garden soil mound at bottom
    draw_soil_mound(img, cx=15.5, cy=26.2, rx=11.2, ry=3.4, pocket_x0=10, pocket_x1=21, pocket_y0=24, pocket_y1=26)
    # Soil pebble highlights on lit top-left mound
    put(img, 7, 25, soil[5])
    put(img, 8, 25, soil[4])
    put(img, 6, 26, soil[4])
    put(img, 23, 25, soil[3])

    # 2. Back half of the dark ruffled 3/4 crown canopy (inside/behind the wide V)
    back_tufts = [
        (11, 5, -1), (15, 5, -1), (19, 5, -1),
        (8, 6, 0), (13, 7, -1), (17, 7, -1), (22, 6, -1),
        (10, 9, -1), (15, 9, -1), (20, 9, -1),
    ]
    for tx, ty, tb in back_tufts:
        draw_ruffle_tuft(img, tx, ty, bright=tb)

    # Fill deep dark crown core behind the V cleft so no holes peek through
    for y in range(5, 13):
        hspan(img, 8, 23, y, fol[1] if y < 9 else fol[0])
    for tx, ty, tb in back_tufts:
        draw_ruffle_tuft(img, tx, ty, bright=tb)

    # 3. Thick bunch of pale green upright ribbed stalks fanning out in a wide V
    # Recessed inner V arms
    draw_celery_stalk(img, x_bot=13.5, y_bot=24, x_top=10.5, y_top=10, w_bot=3.8, w_top=4.2, shade_bias=-1)
    draw_celery_stalk(img, x_bot=17.5, y_bot=24, x_top=20.5, y_top=10, w_bot=3.8, w_top=4.2, shade_bias=-1)

    # Wide V outer arms flaring boldly left and right
    draw_celery_stalk(
        img, x_bot=12.0, y_bot=25, x_top=5.8, y_top=10, w_bot=4.2, w_top=4.8,
        shade_bias=1, outer_left=True,
    )
    draw_celery_stalk(
        img, x_bot=19.0, y_bot=25, x_top=25.2, y_top=10, w_bot=4.2, w_top=4.8,
        shade_bias=-1, outer_right=True,
    )

    # Foreground left-V and right-V thick ribbed stalks
    draw_celery_stalk(
        img, x_bot=13.8, y_bot=25, x_top=10.0, y_top=11, w_bot=4.2, w_top=4.6,
        shade_bias=1,
    )
    draw_celery_stalk(
        img, x_bot=17.2, y_bot=25, x_top=21.0, y_top=11, w_bot=4.2, w_top=4.6,
        shade_bias=0,
    )

    # Central clasping blanched celery heart stalk at the V junction
    draw_celery_stalk(
        img, x_bot=15.5, y_bot=25, x_top=15.5, y_top=14, w_bot=4.4, w_top=3.6,
        shade_bias=1,
    )

    # Clean outer silhouette outline along left and right sides of the V bunch
    for y in range(11, 25):
        row_opaque = [x for x in range(32) if y < 23 and img.getpixel((x, y))[3] == 255]
        if row_opaque:
            put(img, min(row_opaque), y, moss[0])
            put(img, max(row_opaque), y, moss[0])

    # Front soil clods overlapping the rooted base of the celery bunch
    front_soil = [
        (10, 25, soil[0]), (11, 25, soil[2]), (12, 25, soil[3]),
        (13, 26, soil[3]), (14, 26, soil[2]), (15, 25, soil[1]),
        (16, 26, soil[2]), (17, 26, soil[1]), (18, 25, soil[2]),
        (19, 25, soil[1]), (20, 25, soil[1]), (21, 25, soil[0]),
        (11, 26, soil[4]), (12, 26, soil[3]), (19, 26, soil[2]),
    ]
    for sx, sy, sc in front_soil:
        put(img, sx, sy, sc)

    # 4. Lush dark ruffled crown topping the wide-V stalks (3/4 top plane clearly visible)
    front_tufts = [
        # Left high wing of the V crown
        (6, 4, 1), (9, 4, 1), (5, 7, 1), (8, 7, 1), (6, 9, 0), (10, 9, 0),
        # Right high wing of the V crown
        (25, 4, 0), (22, 4, 0), (26, 7, -1), (23, 7, 0), (25, 9, -1), (21, 9, -1),
        # Center V-saddle ruffled clusters bridging the 3/4 top plane
        (13, 6, 1), (18, 6, 0), (15, 8, 0), (13, 10, 0), (18, 10, -1), (15, 11, 0),
    ]
    for tx, ty, tb in front_tufts:
        draw_ruffle_tuft(img, tx, ty, bright=tb)

    # Extra crisp jagged ruffle notches & dark crevices so the crown reads richly ruffled
    crown_details = [
        (4, 5, fol[0]), (3, 7, fol[0]), (4, 6, fol[4]), (7, 3, fol[5]),
        (10, 3, fol[4]), (12, 5, fol[3]), (15, 6, fol[0]), (16, 7, fol[1]),
        (21, 3, fol[3]), (24, 3, fol[3]), (27, 6, fol[2]), (28, 7, fol[0]),
        (7, 11, fol[0]), (11, 11, fol[0]), (15, 13, fol[0]), (20, 11, fol[0]), (24, 11, fol[0]),
    ]
    for dx, dy, dc in crown_details:
        put(img, dx, dy, dc)

    return img


def draw_whole_purple_fig(
    img: Image.Image,
    cx: float,
    cy: float,
    tilt: float,
    rx_belly: float,
    height: int,
    stem_dx: int,
) -> None:
    ink = PAL["ink"]
    roof = PAL["rooftile"]
    pink = PAL["pink"]
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    fol = PAL["foliage"]

    y_top = int(round(cy - height * 0.5))
    y_bot = y_top + height - 1

    inside = set()
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, height - 1)  # 0 at neck top, 1 at plump bottom
        # Plump fig profile: narrow neck at top, wide round belly at t ~ 0.65
        if t < 0.3:
            profile = 0.34 + 0.9 * t
        else:
            u = (t - 0.64) / 0.38
            profile = math.sqrt(max(0.08, 1.0 - 0.72 * u * u))
        rx = rx_belly * profile
        row_cx = cx + tilt * (0.5 - t)
        x0 = int(round(row_cx - rx))
        x1 = int(round(row_cx + rx))
        for x in range(x0, x1 + 1):
            inside.add((x, y))

    for (x, y) in inside:
        is_edge = any(
            (x + ox, y + oy) not in inside
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, ink[0])
            continue

        nx = (x - cx) / max(1.0, rx_belly)
        ny = (y - cy) / max(1.0, height * 0.5)
        light = -0.58 * nx - 0.62 * ny + 0.18
        if light > 0.56:
            col = pave[3]  # Waxy bloom highlight
        elif light > 0.30:
            col = pink[2]
        elif light > 0.06:
            col = pink[1] if (x + y) % 2 == 0 else conc[1]
        elif light > -0.22:
            col = roof[1]
        elif light > -0.45:
            col = ink[2]
        else:
            col = ink[1]
        put(img, x, y, col)

    # Cute green fig stem at top of neck
    sx = int(round(cx + tilt * 0.5)) + stem_dx
    put(img, sx, y_top - 1, fol[5])
    put(img, sx + 1, y_top - 1, fol[3])
    put(img, sx, y_top, fol[4])
    put(img, sx + 1, y_top, fol[1])


def make_split_fig() -> Image.Image:
    """fa-garden-split-fig: 32x16 px."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    ink = PAL["ink"]
    roof = PAL["rooftile"]
    pink = PAL["pink"]
    kin = PAL["kinari"]
    brick = PAL["brick"]
    maple = PAL["maple"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadow under the low oval wooden board
    hspan(img, 6, 25, 15, dwood[0])
    hspan(img, 3, 28, 14, dwood[0])
    put(img, 2, 12, dwood[0])
    put(img, 29, 12, dwood[0])

    # 2. Low oval wooden serving board in 3/4 top-down view
    cx, cy_top, rx, ry = 15.5, 9.3, 14.2, 3.9
    top_plane = set()
    front_body = set()
    for y in range(4, 15):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy_t = (y - cy_top) / ry
            if dx * dx + dy_t * dy_t <= 1.0:
                top_plane.add((x, y))
            dy_b = (y - (cy_top + 1.4)) / ry
            if dx * dx + dy_b * dy_b <= 1.0:
                front_body.add((x, y))

    all_board = top_plane | front_body

    # Front vertical edge thickness of the low board
    for (x, y) in all_board:
        is_outer = any(
            (x + ox, y + oy) not in all_board
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if (x, y) not in top_plane:
            if is_outer:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[3] if x < 11 else wood[2] if x < 21 else wood[1])

    # Top plane of the oval board with warm cedar wood grain
    for (x, y) in top_plane:
        is_top_edge = any(
            (x + ox, y + oy) not in top_plane
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_top_edge:
            if y <= 8:
                put(img, x, y, wood[0])
            else:
                # Lit front bevel edge separating top plane from front rim
                put(img, x, y, cedar[5] if x < 14 else cedar[4] if x < 23 else wood[4])
            continue

        nx = (x - cx) / rx
        ny = (y - cy_top) / ry
        light = -0.45 * nx - 0.55 * ny + 0.2
        grain = ((y * 3 + x // 5) % 3 == 0)
        if light > 0.35:
            col = cedar[4] if grain else cedar[5]
        elif light > 0.0:
            col = cedar[3] if grain else cedar[4]
        else:
            col = wood[4] if grain else cedar[3]
        put(img, x, y, col)

    # Cast shadows of the 3 figs onto the wooden board
    for sx, sy in [
        (5, 10), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10), (11, 10), (7, 11), (8, 11), (9, 11),
        (21, 9), (22, 9), (23, 9), (24, 9), (25, 9), (26, 9), (27, 9), (23, 10), (24, 10), (25, 10),
        (13, 12), (14, 12), (20, 12), (21, 12), (21, 11), (22, 11),
    ]:
        if (sx, sy) in top_plane:
            put(img, sx, sy, wood[2] if sx > 14 else wood[3])

    # 3. Fig 1 (back-right whole plump purple fig)
    draw_whole_purple_fig(img, cx=23.5, cy=5.2, tilt=0.8, rx_belly=4.2, height=8, stem_dx=0)

    # 4. Fig 2 (left whole plump purple fig)
    draw_whole_purple_fig(img, cx=7.2, cy=6.0, tilt=-1.1, rx_belly=4.3, height=9, stem_dx=-1)

    # 5. Fig 3 (foreground upturned pear-shaped split half showing deep pink center)
    # Drawn explicitly row-by-row for crisp pear geometry, pith ring, seeds & lower skin bowl
    o = ink[0]       # darkest purple outline
    s1 = ink[1]      # deep violet underside shadow
    s2 = ink[2]      # violet shadow
    p1 = roof[1]     # dark plum skin
    p2 = pink[1]     # mid plum skin
    rim = pink[0]    # cut skin rim
    w1 = kin[4]      # lit pale cream pith
    w2 = kin[3]      # shaded pale pith
    f1 = pink[3]     # bright pink flesh
    f2 = pink[2]     # mid-deep pink flesh
    f3 = brick[3]    # rich deep pink-crimson flesh
    f4 = maple[3]    # jammy deep pink core
    f5 = maple[2]    # deepest syrupy center hollow
    sd1 = pink[5]    # glistening pale seed fleck
    sd2 = pink[4]    # soft pink seed fleck
    st1 = fol[5]     # stem highlight
    st2 = fol[3]     # stem base

    split_rows = {
        4: [
            (15, o), (16, rim), (17, rim), (18, rim), (19, o),
        ],
        5: [
            (10, st1), (11, o), (12, rim), (13, rim), (14, rim),
            (15, w1), (16, w1), (17, w1), (18, w1), (19, w2), (20, rim), (21, o),
        ],
        6: [
            (10, st2), (11, o), (12, w1), (13, w1), (14, f1),
            (15, sd1), (16, f3), (17, f4), (18, sd2), (19, f2), (20, w2), (21, rim), (22, o),
        ],
        7: [
            (10, o), (11, p2), (12, w1), (13, f2), (14, f3),
            (15, f4), (16, f5), (17, sd1), (18, f4), (19, f1), (20, w2), (21, rim), (22, o),
        ],
        8: [
            (11, o), (12, rim), (13, w2), (14, sd2), (15, f3),
            (16, f2), (17, f4), (18, sd2), (19, f2), (20, w2), (21, p1), (22, o),
        ],
        9: [
            (11, o), (12, p2), (13, p1), (14, rim), (15, w2),
            (16, w2), (17, w2), (18, w2), (19, w2), (20, rim), (21, s2), (22, o),
        ],
        10: [
            (12, o), (13, p2), (14, p2), (15, p1), (16, p1),
            (17, p1), (18, s2), (19, s1), (20, s1), (21, o),
        ],
        11: [
            (13, o), (14, o), (15, s1), (16, s2), (17, s1),
            (18, s1), (19, s1), (20, o),
        ],
        12: [
            (15, o), (16, o), (17, o), (18, o), (19, o),
        ],
    }
    for y, pixels in split_rows.items():
        for x, col in pixels:
            put(img, x, y, col)

    return img


def make_strawberry_topiary() -> Image.Image:
    """fa-garden-strawberry-topiary: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    moss = PAL["moss"]

    # 1. 3/4 oval soil bed & contact shadow at bottom
    draw_soil_mound(img, cx=16.0, cy=27.0, rx=9.6, ry=2.6, pocket_x0=13, pocket_x1=19, pocket_y0=25, pocket_y1=27)
    put(img, 9, 26, soil[5])
    put(img, 10, 26, soil[4])
    put(img, 22, 27, soil[2])

    # 2. Short bare wooden trunk clearly visible above the soil (y=21..26)
    trunk_pixels = [
        # Root flare into the soil at y=26
        (13, 26, wood[0]), (14, 26, wood[4]), (15, 26, wood[3]), (16, 26, wood[2]),
        (17, 26, wood[1]), (18, 26, wood[1]), (19, 26, wood[0]),
        # Trunk base y=25
        (13, 25, wood[0]), (14, 25, wood[5]), (15, 25, wood[4]), (16, 25, wood[3]),
        (17, 25, wood[2]), (18, 25, wood[0]),
        # Mid bare trunk y=23..24
        (14, 24, wood[0]), (15, 24, wood[5]), (16, 24, wood[3]), (17, 24, wood[1]), (18, 24, wood[0]),
        (14, 23, wood[0]), (15, 23, wood[4]), (16, 23, wood[3]), (17, 23, wood[1]), (18, 23, wood[0]),
        # Upper trunk shaded under the topiary tip y=22
        (14, 22, wood[0]), (15, 22, wood[2]), (16, 22, wood[1]), (17, 22, wood[1]), (18, 22, wood[0]),
    ]
    for tx, ty, tc in trunk_pixels:
        put(img, tx, ty, tc)

    # 3. Clipped shrub forming a broad inverted teardrop (broad top shoulders, tapered bottom tip)
    # Profile rx by y from y=3 (top dome) to y=21 (narrow rounded bottom tip over trunk)
    teardrop_rx = {
        3: 5,
        4: 7,
        5: 9,
        6: 10,
        7: 11,
        8: 11,
        9: 11,
        10: 10,
        11: 10,
        12: 9,
        13: 9,
        14: 8,
        15: 7,
        16: 6,
        17: 5,
        18: 4,
        19: 3,
        20: 2,
        21: 1,
    }
    cx_shrub = 16
    shrub_inside = set()
    for y, rx in teardrop_rx.items():
        for x in range(cx_shrub - rx, cx_shrub + rx + 1):
            shrub_inside.add((x, y))

    for (x, y) in shrub_inside:
        is_edge = any(
            (x + ox, y + oy) not in shrub_inside
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, fol[0])
            continue

        rx_row = max(2.0, float(teardrop_rx[y]))
        nx = (x - cx_shrub) / 11.0
        # 3/4 perspective: y=3..11 is the upward-facing top dome (~45% of shrub height),
        # y=12..21 is the tapering front face
        ny = (y - 9.5) / 10.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, (x - cx_shrub) ** 2 / (rx_row ** 2 + 1.0))))
        light = -0.52 * nx - 0.58 * ny + 0.44 * nz

        # Clipped boxwood foliage texture + subtle strawberry-topiary dimple lattice
        tuft = ((x * 5 + y * 9) % 4 - 1.5) * 0.05
        v = light + tuft
        if v > 0.62:
            col = fol[5]
        elif v > 0.34:
            col = fol[4]
        elif v > 0.06:
            col = fol[3]
        elif v > -0.22:
            col = fol[2]
        else:
            col = fol[1]

        # Subtle clipped dimple speckles echoing a strawberry topiary
        if 10 <= y <= 19 and (y % 3 == 1) and ((x + (y // 3) * 2) % 4 == 0):
            if abs(x - cx_shrub) <= rx_row - 2:
                col = fol[2] if v > 0.25 else fol[1]
                if (x, y + 1) in shrub_inside and v > 0.0:
                    put(img, x, y, col)
                    continue

        put(img, x, y, col)

    # Small sunlit clipped leaf highlights on the top-left upper shoulder
    for hx, hy in [(9, 6), (10, 5), (8, 9), (9, 10), (11, 10), (10, 12)]:
        put(img, hx, hy, fol[6])
    # Tiny clipped highlight pips right below front dimples
    for hx, hy in [(12, 14), (16, 14), (14, 17), (10, 14), (20, 14), (18, 17)]:
        if (hx, hy) in shrub_inside:
            put(img, hx, hy, fol[5] if hx <= 16 else fol[4])

    # 4. Five pointed crown leaves sitting atop the broad upper dome of the shrub
    lo = grn[0]  # crisp dark leaf outline
    l1 = grn[2]  # shaded leaf side
    l2 = grn[3]  # mid leaf tone
    l3 = grn[4]  # lit leaf side
    lh = grn[5]  # bright leaf midrib / highlight
    sh = fol[0]  # 1px cast shadow onto clipped shrub below crown leaves

    # Cast shadows directly beneath the 5 crown leaves for crisp 3D separation
    shadow_pts = [
        (8, 4), (9, 5), (10, 5),
        (22, 5), (23, 5), (24, 4),
        (5, 9), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10), (11, 10), (12, 9),
        (20, 9), (21, 10), (22, 10), (23, 10), (24, 10), (25, 10), (26, 10), (27, 9),
        (14, 11), (15, 12), (16, 13), (17, 12), (18, 11),
    ]
    for sx, sy in shadow_pts:
        if (sx, sy) in shrub_inside:
            put(img, sx, sy, sh)

    crown_leaves = [
        # Leaf 1: Back-Left pointed leaf -> sharp tip at (8, 2)
        (8, 2, lo), (9, 2, lo),
        (8, 3, lo), (9, 3, lh), (10, 3, l3), (11, 3, l3), (12, 3, lo),
        (9, 4, lo), (10, 4, l2), (11, 4, lh), (12, 4, l3), (13, 4, l3), (14, 4, lo),
        (11, 5, lo), (12, 5, l1), (13, 5, lh), (14, 5, l2),

        # Leaf 2: Back-Right pointed leaf -> sharp tip at (24, 2)
        (23, 2, lo), (24, 2, lo),
        (20, 3, lo), (21, 3, l3), (22, 3, l2), (23, 3, l3), (24, 3, lo),
        (18, 4, lo), (19, 4, l3), (20, 4, l2), (21, 4, l3), (22, 4, l1), (23, 4, lo),
        (18, 5, l2), (19, 5, l3), (20, 5, l1), (21, 5, lo),

        # Leaf 3: Mid-Left pointed leaf -> sharp tip at (4, 8)
        (9, 6, lo), (10, 6, lo), (11, 6, l3), (12, 6, l3), (13, 6, l3), (14, 6, l2),
        (5, 7, lo), (6, 7, lo), (7, 7, l3), (8, 7, l3), (9, 7, lh), (10, 7, lh), (11, 7, lh), (12, 7, l3), (13, 7, l2),
        (4, 8, lo), (5, 8, lh), (6, 8, lh), (7, 8, lh), (8, 8, l2), (9, 8, l2), (10, 8, l1), (11, 8, l1), (12, 8, lo),
        (5, 9, lo), (6, 9, lo), (7, 9, lo), (8, 9, lo), (9, 9, lo), (10, 9, lo), (11, 9, lo),

        # Leaf 4: Mid-Right pointed leaf -> sharp tip at (28, 8)
        (18, 6, l2), (19, 6, l3), (20, 6, l3), (21, 6, l2), (22, 6, lo), (23, 6, lo),
        (19, 7, l2), (20, 7, l3), (21, 7, l3), (22, 7, l3), (23, 7, l2), (24, 7, l2), (25, 7, l2), (26, 7, lo), (27, 7, lo),
        (20, 8, lo), (21, 8, l1), (22, 8, l1), (23, 8, l1), (24, 8, l2), (25, 8, l3), (26, 8, l3), (27, 8, l2), (28, 8, lo),
        (21, 9, lo), (22, 9, lo), (23, 9, lo), (24, 9, lo), (25, 9, lo), (26, 9, lo), (27, 9, lo),

        # Leaf 5: Front-Center pointed leaf -> sharp tip at (16, 12)
        (15, 6, l3), (17, 6, l2),
        (14, 7, lo), (15, 7, l3), (16, 7, lh), (17, 7, l2), (18, 7, lo),
        (13, 8, lo), (14, 8, l3), (15, 8, l3), (16, 8, lh), (17, 8, l2), (18, 8, l1), (19, 8, lo),
        (13, 9, lo), (14, 9, l3), (15, 9, l3), (16, 9, lh), (17, 9, l2), (18, 9, l1), (19, 9, lo),
        (14, 10, lo), (15, 10, l3), (16, 10, lh), (17, 10, l1), (18, 10, lo),
        (15, 11, lo), (16, 11, l3), (17, 11, lo),
        (16, 12, lo),
    ]
    for lx, ly, lc in crown_leaves:
        put(img, lx, ly, lc)

    # Central clipped calyx stem nub uniting the 5 pointed crown leaves
    stem_nub = [
        (15, 4, moss[0]), (16, 4, moss[0]), (17, 4, moss[0]),
        (15, 5, moss[4]), (16, 5, moss[5]), (17, 5, moss[2]),
        (16, 6, moss[3]),
    ]
    for nx, ny, nc in stem_nub:
        put(img, nx, ny, nc)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to keep standard Pillow drawing module ready if needed
    _ = ImageDraw

    sprites = [
        ("fa-garden-prize-celery", (32, 32), make_prize_celery()),
        ("fa-garden-split-fig", (32, 16), make_split_fig()),
        ("fa-garden-strawberry-topiary", (32, 32), make_strawberry_topiary()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()