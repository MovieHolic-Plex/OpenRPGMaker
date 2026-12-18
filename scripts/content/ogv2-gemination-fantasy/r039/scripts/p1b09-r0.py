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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def stamp_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    if not rows:
        return
    width = len(rows[0])
    for dy, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {dy} length {len(row)} != expected {width}")
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_contact_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    inner_col: tuple[int, int, int, int],
    outer_col: tuple[int, int, int, int],
) -> None:
    for y in range(img.height):
        for x in range(img.width):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.62:
                put_px(img, x, y, inner_col)
            elif d2 <= 1.0:
                put_px(img, x, y, outer_col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def build_galley_citrus_press() -> Image.Image:
    """32x32: Thick brass lever above a halved green lime, yellow bowl in cutaway teak base."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = PAL["wood"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    fo = PAL["foliage"]
    gr = PAL["green"]
    st = PAL["steel"]
    cr = PAL["cream"]

    # 1. Soft opaque contact shadow under teak base and projecting bowl
    draw_contact_shadow(img, 15.5, 28.6, 11.8, 2.1, PAL["ink"][0], PAL["ink"][1])

    # 2. Teak base - 3/4 top-down perspective block (y=14..28, x=5..26)
    # Top plane with slight perspective taper toward rear (y=14..19)
    top_spans = {
        14: (7, 24),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
    }
    for y, (lx, rx) in top_spans.items():
        for x in range(lx, rx + 1):
            if y == 14 or x == lx or x == rx:
                put_px(img, x, y, w[0])
            elif y == 15 and x < 19:
                put_px(img, x, y, w[6])
            elif x == lx + 1 and y < 19:
                put_px(img, x, y, w[6])
            elif x >= 20:
                put_px(img, x, y, w[4])
            else:
                put_px(img, x, y, w[5])

    # Subtle teak woodgrain streaks on top plane
    for gx in (8, 9, 10, 17, 18):
        put_px(img, gx, 16, fw[4])
    for gx in (7, 8, 21, 22, 23):
        put_px(img, gx, 18, w[4] if gx < 15 else w[3])

    # Front ridge bevel at y=19 (left pillar, center cutaway slot, right pillar)
    for x in range(6, 10):
        put_px(img, x, 19, w[6])
    for x in range(10, 22):
        put_px(img, x, 19, dw[0])
    for x in range(22, 26):
        put_px(img, x, 19, w[4])

    # Recessed brass strainer plate on top deck beneath lime (x=10..18, y=16..18)
    draw.rectangle([10, 16, 18, 18], fill=yl[2], outline=yl[0])
    put_px(img, 11, 17, yl[3])
    put_px(img, 17, 17, yl[1])

    # Front face of teak base (y=20..28) with deep cutaway front bay (x=10..21)
    for y in range(20, 29):
        # Left teak pillar (x=5..10)
        if y == 28:
            for x in range(5, 11):
                put_px(img, x, y, w[0])
        else:
            put_px(img, 5, y, w[0])
            put_px(img, 6, y, w[5])
            put_px(img, 7, y, w[4])
            put_px(img, 8, y, w[4])
            put_px(img, 9, y, w[3])
            put_px(img, 10, y, dw[0])

        # Right teak pillar (x=21..26)
        if y == 28:
            for x in range(21, 27):
                put_px(img, x, y, w[0])
        else:
            put_px(img, 21, y, dw[0])
            put_px(img, 22, y, w[4])
            put_px(img, 23, y, w[3])
            put_px(img, 24, y, w[2])
            put_px(img, 25, y, w[1])
            put_px(img, 26, y, w[0])

    # Teak grain & brass corner pins on front pillars
    put_px(img, 7, 23, w[3])
    put_px(img, 8, 23, w[3])
    put_px(img, 6, 25, w[4])
    put_px(img, 7, 25, w[3])
    put_px(img, 23, 22, w[2])
    put_px(img, 24, 22, w[1])
    put_px(img, 23, 25, w[2])
    put_px(img, 24, 25, w[1])
    # Brass corner rivets
    put_px(img, 7, 21, yl[4])
    put_px(img, 7, 26, yl[3])
    put_px(img, 24, 21, yl[3])
    put_px(img, 24, 26, yl[2])

    # Deep cutaway front recess interior (x=11..20, y=20..27)
    for y in range(20, 28):
        for x in range(11, 21):
            if y == 20:
                put_px(img, x, y, dw[0])
            elif y >= 26:
                put_px(img, x, y, w[0] if y == 27 else w[2])
            else:
                put_px(img, x, y, dw[1] if x < 15 else dw[2])

    # Small brass juice spout overhanging cutaway + falling lime droplet
    put_px(img, 13, 19, yl[0])
    put_px(img, 14, 19, yl[4])
    put_px(img, 15, 19, yl[3])
    put_px(img, 16, 19, yl[1])
    put_px(img, 17, 19, yl[0])
    put_px(img, 14, 20, yl[3])
    put_px(img, 15, 20, fo[6])  # fresh lime juice drop entering bowl

    # 3. Yellow collecting bowl seated in the cutaway front (x=10..21, y=21..29)
    bowl_map = {
        "0": yl[0],
        "1": yl[1],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
        "5": yl[5],
        "g": fo[5],
        "G": fo[6],
        "L": gr[5],
        "W": cr[6],
    }
    bowl_rows = [
        "..01444310..",
        ".055WGLg310.",
        "05GGGGgg4310",
        "045555443210",
        "045544443210",
        "034444332210",
        ".0344332210.",
        "..01332210..",
        "...000000...",
    ]
    stamp_grid(img, 10, 21, bowl_rows, bowl_map)

    # 4. Halved green lime seated cut-side up on the press plate (x=10..18, y=12..17)
    lime_map = {
        "0": fo[0],
        "2": gr[2],
        "3": gr[3],
        "4": fo[4],
        "p": gr[5],
        "w": cr[6],
        "g": fo[5],
        "G": fo[6],
    }
    lime_rows = [
        "..00000..",
        ".0pGGgp0.",
        "0pGGwggp0",
        "04pGggp20",
        ".0443320.",
        "..00000..",
    ]
    stamp_grid(img, 10, 12, lime_rows, lime_map)

    # 5. Thick brass lever, plunger rod, pressing bell & rear brass column (x=4..24, y=1..16)
    brass_map = {
        "0": yl[0],
        "1": yl[1],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
        "5": yl[5],
        "d": st[0],
        "s": st[2],
        "S": st[5],
    }
    brass_rows = [
        ".0000................",
        "05554000.............",
        "054432544300.........",
        "043211443Ss44300.....",
        ".00000002S2334430430.",
        ".........dSs00023Ss20",
        ".........dSs...044220",
        "........04430...0420.",
        ".......0544310..0420.",
        ".......0011100..0420.",
        "................0420.",
        "................0420.",
        "................0420.",
        "................0420.",
        "...............044320",
        "...............001100",
    ]
    stamp_grid(img, 4, 1, brass_rows, brass_map)

    return img


def build_porthole_linen_hamper() -> Image.Image:
    """32x32: Round sailcloth hamper, brass porthole top rim, striped sailor shirt spilling out."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cr = PAL["cream"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    bl = PAL["blue"]
    st = PAL["steel"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the cylindrical hamper base
    draw_contact_shadow(img, 15.5, 28.4, 10.6, 2.2, ink[0], ink[1])

    # 2. Round sailcloth hamper body (cylindrical 3/4 view, x=6..25, y=11..28)
    for x in range(6, 26):
        dx_norm = (x - 15.5) / 9.8
        curve = math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        bot_y = int(round(25.3 + 2.7 * curve))
        top_y = 11 if 7 <= x <= 24 else 13

        for y in range(top_y, bot_y + 1):
            is_left_edge = (x == 6) or (x == 7 and y < 13) or (x == 7 and y >= 26)
            is_right_edge = (x == 25) or (x == 24 and y < 13) or (x == 24 and y >= 26)
            if y == bot_y or is_left_edge or is_right_edge:
                put_px(img, x, y, cr[0])
                continue

            # Bottom reinforced stitched canvas hem band
            if y == bot_y - 3:
                put_px(img, x, y, cr[2] if x < 18 else cr[1])
                continue
            if y >= bot_y - 2:
                if x < 11:
                    put_px(img, x, y, cr[4])
                elif x < 17:
                    put_px(img, x, y, cr[3])
                elif x < 21:
                    put_px(img, x, y, cr[2])
                else:
                    put_px(img, x, y, cr[1])
                continue

            # Cylindrical top-left lit canvas shading
            if x <= 7:
                col = cr[4]
            elif x <= 9:
                col = cr[5]
            elif x <= 13:
                col = cr[6] if y < 19 else cr[5]
            elif x <= 16:
                col = cr[5] if y < 18 else cr[4]
            elif x <= 19:
                col = cr[4] if y < 17 else cr[3]
            elif x <= 22:
                col = cr[3] if y < 16 else cr[2]
            else:
                col = cr[1]
            put_px(img, x, y, col)

    # Sailmaker vertical stitched seam & subtle fabric slouch creases on hamper front
    for y in range(14, 26):
        put_px(img, 10, y, cr[3] if y % 2 == 0 else cr[4])
        if y % 2 == 1 and y < 24:
            put_px(img, 9, y, cr[6])
    # Soft diagonal canvas folds
    for fx, fy, fcol in [
        (11, 18, cr[4]), (12, 19, cr[3]), (13, 19, cr[3]), (14, 20, cr[3]),
        (11, 17, cr[6]), (12, 18, cr[6]), (13, 18, cr[5]),
        (8, 21, cr[4]), (9, 22, cr[3]), (10, 22, cr[3]),
    ]:
        put_px(img, fx, fy, fcol)

    # Cast shadow on right side of sailcloth from the spilling sailor shirt
    for sy in range(13, 21):
        for sx in range(15, 25):
            if sx <= 24 and img.getpixel((sx, sy))[3] == 255 and img.getpixel((sx, sy)) != cr[0]:
                if (sx == 15 and 13 <= sy <= 18) or (sx == 16 and 14 <= sy <= 19) or (sy == 20 and 18 <= sx <= 22):
                    put_px(img, sx, sy, cr[2] if sx == 15 else cr[1])
                elif sx >= 17 and sy <= 19:
                    put_px(img, sx, sy, cr[1])

    # 3. Brass porthole rim around open top (3/4 top-down ellipse, x=5..26, y=3..14)
    cx, cy = 15.5, 8.2
    rx_out, ry_out = 10.6, 5.2
    rx_in, ry_in = 7.2, 3.1

    # Lower brass collar lip clamping hamper mouth (gives 3D thickness to porthole ring)
    for y in range(6, 15):
        for x in range(5, 27):
            d_skirt = ((x - cx) / rx_out) ** 2 + ((y - (cy + 1.0)) / ry_out) ** 2
            d_top = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            if d_skirt <= 1.0 and d_top > 1.0:
                d_skirt_inner = ((x - cx) / (rx_out - 1.0)) ** 2 + ((y - (cy + 1.0)) / (ry_out - 0.9)) ** 2
                if d_skirt_inner > 1.0:
                    put_px(img, x, y, yl[0])
                else:
                    put_px(img, x, y, yl[2] if x < 16 else yl[1])

    # Main beveled brass porthole flange & open interior
    for y in range(3, 15):
        for x in range(5, 27):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            if d_out > 1.0:
                continue
            d_in = ((x - cx) / rx_in) ** 2 + ((y - (cy - 0.1)) / ry_in) ** 2

            if d_in < 0.78:
                # Open top interior filled with folded ship linens
                if y <= 6:
                    put_px(img, x, y, cw[0] if x > 11 else cw[1])
                elif x < 12:
                    put_px(img, x, y, wh[5] if (x + y) % 3 != 0 else cw[3])
                else:
                    put_px(img, x, y, cw[3] if y < 9 else wh[4])
            elif d_in <= 1.05:
                # Inner brass rim edge
                put_px(img, x, y, yl[0] if y <= 8 else yl[4])
            else:
                # Outer perimeter outline check
                d_edge = ((x - cx) / (rx_out - 0.95)) ** 2 + ((y - cy) / (ry_out - 0.85)) ** 2
                if d_edge > 1.0:
                    put_px(img, x, y, yl[0])
                else:
                    # Metallic top-left lighting across the brass porthole flange
                    light = -0.65 * ((x - cx) / rx_out) - 0.55 * ((y - cy) / ry_out)
                    if light > 0.32:
                        put_px(img, x, y, yl[5])
                    elif light > 0.02:
                        put_px(img, x, y, yl[4])
                    elif light > -0.28:
                        put_px(img, x, y, yl[3])
                    else:
                        put_px(img, x, y, yl[2])

    # Crisp folded linen highlight inside left half of open hamper mouth
    for lx, ly, lcol in [
        (10, 7, wh[6]), (11, 7, wh[6]), (12, 7, wh[5]),
        (9, 8, wh[5]), (10, 8, wh[6]), (11, 8, cw[3]), (12, 8, wh[5]), (13, 8, wh[6]),
        (10, 9, cw[2]), (11, 9, wh[5]), (12, 9, wh[6]), (13, 9, cw[4]),
    ]:
        put_px(img, lx, ly, lcol)

    # Porthole hardware: rear hinge block, left & right dog-latch lugs, and flange rivets
    # Rear brass hinge lug (x=14..17, y=2..4)
    stamp_grid(
        img,
        14,
        2,
        [
            "0000",
            "0530",
            "0420",
        ],
        {"0": yl[0], "2": yl[2], "3": yl[3], "4": yl[4], "5": yl[5]},
    )
    # Left porthole dog-latch clamp ear (x=3..5, y=7..10)
    stamp_grid(
        img,
        3,
        7,
        [
            ".00",
            "0S4",
            "032",
            ".00",
        ],
        {"0": yl[0], "2": yl[2], "3": yl[3], "4": yl[4], "S": st[6]},
    )
    # Right-rear dog-latch ear (x=26..27, y=6..8)
    stamp_grid(
        img,
        26,
        6,
        [
            "0.",
            "30",
            "10",
        ],
        {"0": yl[0], "1": yl[1], "3": yl[3]},
    )
    # Front-left dog-latch bolt lug (x=10..11, y=12..14)
    put_px(img, 10, 12, yl[5])
    put_px(img, 11, 12, yl[2])
    put_px(img, 10, 13, st[5])
    put_px(img, 11, 13, yl[1])
    put_px(img, 10, 14, yl[0])
    put_px(img, 11, 14, yl[0])

    # Porthole flange rivets on visible brass arc
    for rx_p, ry_p in [(8, 5), (11, 4), (20, 4), (7, 10), (14, 12)]:
        put_px(img, rx_p, ry_p, yl[5])
        put_px(img, rx_p + 1, ry_p, yl[1])

    # 4. Striped sailor shirt billowing inside top and spilling over right side (x=14..29, y=6..22)
    shirt_map = {
        "k": cw[0],
        "W": wh[6],
        "w": wh[5],
        "m": wh[4],
        "s": wh[2],
        "n": bl[0],
        "B": bl[4],
        "b": bl[3],
        "d": bl[2],
        "u": bl[1],
    }
    shirt_rows = [
        "..kkkkk.........",
        ".kWWWWWkk.......",
        "nBBbbbbddnn.....",
        "kWWWwwwwmmmk....",
        ".kWWwwwwkWWwkk..",
        ".nBBbbbdnBBbbdn.",
        "..kWWwwwmkWWwwmk",
        "..kWWwwsmkWWwwsk",
        "..nBBbbdunnBBbdn",
        "...kWWwwmk.kWWwk",
        "...kWWwsmk.nBBbn",
        "...nBBbdun.kWWwk",
        "....kwwwsk.kWWsk",
        ".....kkkk..nBBdn",
        "...........kWWwk",
        "...........nbbun",
        "............knnk",
    ]
    stamp_grid(img, 14, 6, shirt_rows, shirt_map)

    return img


def draw_broad_leaf(
    img: Image.Image,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    half_w: float,
    ramp: list[tuple[int, int, int, int]],
    shade_shift: int = 0,
) -> None:
    """Rasterize one broad pointed tropical leaf with dark outline, split lamina shading, and midrib."""
    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    if length < 1e-5:
        return
    ux, uy = vx / length, vy / length
    px_dir, py_dir = -uy, ux

    inside: set[tuple[int, int]] = set()
    meta: dict[tuple[int, int], tuple[float, float]] = {}

    min_x = max(0, int(math.floor(min(bx, tx) - half_w - 2)))
    max_x = min(img.width - 1, int(math.ceil(max(bx, tx) + half_w + 2)))
    min_y = max(0, int(math.floor(min(by, ty) - half_w - 2)))
    max_y = min(img.height - 1, int(math.ceil(max(by, ty) + half_w + 2)))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            rx = x - bx
            ry = y - by
            along = rx * ux + ry * uy
            t = along / length
            if t < -0.05 or t > 1.02:
                continue
            tc = max(0.0, min(1.0, t))
            profile = math.sin(math.pi * (tc ** 0.72)) * half_w
            perp = rx * px_dir + ry * py_dir
            if abs(perp) <= profile + 0.15:
                inside.add((x, y))
                meta[(x, y)] = (tc, perp)

    # Top-left light direction
    lx_dir, ly_dir = -0.707, -0.707
    side_dot = px_dir * lx_dir + py_dir * ly_dir

    for (x, y) in inside:
        is_border = any(
            (nx, ny) not in inside
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put_px(img, x, y, ramp[0])
            continue

        tc, perp = meta[(x, y)]
        # Central midrib vein highlight
        if abs(perp) <= 0.52 and 0.18 <= tc <= 0.84:
            idx = min(len(ramp) - 1, max(1, 3 + shade_shift))
            put_px(img, x, y, ramp[idx])
            continue

        lit_half = (perp * side_dot) >= 0.0
        base_idx = 3 if lit_half else 2
        if tc < 0.25:
            base_idx -= 1
        idx = min(len(ramp) - 1, max(1, base_idx + shade_shift))
        put_px(img, x, y, ramp[idx])


def build_island_hibiscus() -> Image.Image:
    """32x32: One scarlet hibiscus facing upward and a second facing left above broad dark leaves."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fo = PAL["foliage"]
    gr = PAL["green"]
    rd = PAL["red"]
    mp = PAL["maple"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow grounding the low leaf mound
    draw_contact_shadow(img, 16.0, 28.5, 13.0, 2.2, ink[0], fo[0])

    # Dark foliage core fill inside the mound center so zero background leaks between leaves
    for y in range(15, 27):
        span = int(round(11.5 * math.sqrt(max(0.0, 1.0 - ((y - 21.5) / 7.2) ** 2))))
        for x in range(16 - span, 16 + span + 1):
            put_px(img, x, y, fo[0] if y >= 25 else fo[1])

    # 2. Low mound of broad dark leaves (10 overlapping broad ovate leaves, back-to-front)
    dark_foliage = [fo[0], fo[1], fo[2], fo[3], fo[4]]
    dark_emerald = [gr[0], gr[1], gr[2], gr[3]]

    # Back & upper-crown leaves
    draw_broad_leaf(img, 13.0, 17.5, 3.0, 14.0, 3.3, dark_foliage, shade_shift=0)
    draw_broad_leaf(img, 19.5, 17.5, 29.5, 15.0, 3.3, dark_emerald, shade_shift=-1)
    draw_broad_leaf(img, 16.0, 18.0, 14.5, 11.0, 3.5, dark_foliage, shade_shift=0)

    # Mid-tier broad leaves spreading left and right
    draw_broad_leaf(img, 11.0, 19.5, 1.5, 22.5, 3.6, dark_foliage, shade_shift=1)
    draw_broad_leaf(img, 21.0, 19.5, 30.0, 23.0, 3.6, dark_foliage, shade_shift=-1)
    draw_broad_leaf(img, 14.5, 18.5, 8.0, 24.5, 3.6, dark_emerald, shade_shift=0)
    draw_broad_leaf(img, 18.0, 18.5, 24.5, 24.5, 3.6, dark_foliage, shade_shift=-1)

    # Front drooping skirt of broad dark leaves
    draw_broad_leaf(img, 12.5, 20.0, 6.0, 28.0, 3.6, dark_foliage, shade_shift=0)
    draw_broad_leaf(img, 19.5, 20.0, 25.0, 28.0, 3.6, dark_emerald, shade_shift=-1)
    draw_broad_leaf(img, 16.0, 20.0, 15.5, 28.8, 3.9, dark_foliage, shade_shift=0)

    flower_map = {
        "0": rd[0],
        "m": mp[1],
        "1": rd[1],
        "2": rd[2],
        "3": rd[3],
        "4": rd[4],
        "5": rd[5],
        "y": yl[0],
        "Y": yl[4],
        "P": yl[5],
        "g": fo[0],
        "c": fo[2],
        "C": fo[3],
    }

    # 3. Scarlet hibiscus #1 - facing upward (5 broad petals + central stamen rising up, x=14..28, y=2..14)
    upward_hibiscus = [
        "......yyy......",
        ".....yPPYy.....",
        "..000yY5Yy000..",
        ".0554405044330.",
        ".0544435344320.",
        "001343151332100",
        "054431m4m133320",
        "05443mm0mm33320",
        "044331mmm133220",
        ".0332133312220.",
        "..00044332000..",
        "....0433320....",
        ".....00000.....",
    ]
    stamp_grid(img, 14, 2, upward_hibiscus, flower_map)

    # 4. Scarlet hibiscus #2 - facing left (green calyx on right, trumpet opening left + stamen left, x=1..13, y=6..19)
    left_hibiscus = [
        ".....0000....",
        "....055440...",
        "...05445540..",
        "...043154430.",
        "...032144330.",
        ".yy021m1432g.",
        "yPPY0m0m33CCg",
        "yPY5554m32Cc0",
        ".yy011mm13ccg",
        "...0321332gg.",
        "...032143320.",
        "...03323320..",
        "....033220...",
        ".....0000....",
    ]
    stamp_grid(img, 1, 6, left_hibiscus, flower_map)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-galley-citrus-press": build_galley_citrus_press(),
        "fa-porthole-linen-hamper": build_porthole_linen_hamper(),
        "fa-island-hibiscus": build_island_hibiscus(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()