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
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(draw: ImageDraw.ImageDraw, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x1, y1, x2, y2], fill=color)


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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_marble_bolster() -> Image.Image:
    """id 'fa-court-marble-bolster': 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ramps
    M_DARK = PAL["concrete"][0]  # Shadowed marble bottom/right outline
    W = PAL["white"]             # W[0]..W[6] white marble ramp
    B = PAL["blue"]              # B[0]..B[5] blue bolster ramp
    SH = PAL["asphalt"]          # SH[0]..SH[2] opaque contact shadow

    # 1. Soft opaque contact shadows under the two wide carved feet & valance
    for fx0, fx1 in ((5, 19), (28, 42)):
        hline(img, fx0 + 1, fx1 - 1, 27, SH[1])
        hline(img, fx0, fx1, 28, SH[1])
        hline(img, fx0, fx1, 29, SH[2])
        hline(img, fx0 + 2, fx1 - 2, 30, SH[2])
        rect(draw, fx0 + 1, 28, fx1 - 1, 29, SH[0])
    hline(img, 18, 29, 25, SH[1])
    hline(img, 19, 28, 26, SH[2])

    # 2. Two wide carved marble feet (left: x=6..18, right: x=29..41, y=22..28)
    for fx0, is_right in ((6, False), (29, True)):
        # Upper recessed neck directly below bench apron (y=23)
        hline(img, fx0 + 1, fx0 + 11, 23, M_DARK)
        hline(img, fx0 + 2, fx0 + 10, 23, W[1] if not is_right else W[0])

        # Fluted carved block (y=24..25)
        for yy in (24, 25):
            put(img, fx0 + 1, yy, W[0] if not is_right else M_DARK)
            put(img, fx0 + 11, yy, M_DARK)
            # Three carved vertical lobes separated by deep flutes at +4 and +8
            lobe_l = W[5] if not is_right else W[4]
            lobe_m = W[4] if not is_right else W[3]
            lobe_r = W[3] if not is_right else W[2]
            flute = W[0] if yy == 24 else W[1]
            put(img, fx0 + 2, yy, lobe_l)
            put(img, fx0 + 3, yy, lobe_m)
            put(img, fx0 + 4, yy, flute)
            put(img, fx0 + 5, yy, lobe_l)
            put(img, fx0 + 6, yy, lobe_m)
            put(img, fx0 + 7, yy, lobe_r)
            put(img, fx0 + 8, yy, flute)
            put(img, fx0 + 9, yy, lobe_m)
            put(img, fx0 + 10, yy, lobe_r)

        # Wide stepped plinth pad (y=26..28, width 13px)
        put(img, fx0, 26, W[0] if not is_right else M_DARK)
        hline(img, fx0 + 1, fx0 + 6, 26, W[6] if not is_right else W[5])
        hline(img, fx0 + 7, fx0 + 11, 26, W[4] if not is_right else W[3])
        put(img, fx0 + 12, 26, M_DARK)

        put(img, fx0, 27, M_DARK)
        hline(img, fx0 + 1, fx0 + 5, 27, W[4] if not is_right else W[3])
        hline(img, fx0 + 6, fx0 + 9, 27, W[3] if not is_right else W[2])
        hline(img, fx0 + 10, fx0 + 11, 27, W[1])
        put(img, fx0 + 12, 27, M_DARK)

        hline(img, fx0 + 1, fx0 + 11, 28, M_DARK)

    # 3. Bench seat 3/4 top plane & carved front fascia (x=9..38, y=12..23)
    hline(img, 9, 38, 12, W[0])
    for yy in range(13, 18):
        for xx in range(9, 39):
            if xx < 23:
                col = W[6] if yy >= 15 else W[5]
            elif xx < 32:
                col = W[5]
            else:
                col = W[4]
            put(img, xx, yy, col)

    # Subtle diagonal grey-lavender veins on white marble seat top plane
    veins = [
        (13, 15, W[3]), (14, 15, W[2]), (15, 16, W[3]), (16, 16, W[3]), (17, 17, W[4]),
        (23, 14, W[3]), (24, 15, W[3]), (25, 15, W[2]), (26, 16, W[3]), (27, 17, W[3]),
        (33, 15, W[3]), (34, 16, W[2]), (35, 17, W[3]),
    ]
    for vx, vy, vc in veins:
        put(img, vx, vy, vc)

    # Contact shadow on marble top plane directly in front of the bolster
    hline(img, 10, 37, 13, W[1])
    hline(img, 11, 25, 14, W[3])
    hline(img, 26, 37, 14, W[2])

    # Molded bullnose front lip (y=18)
    hline(img, 9, 26, 18, W[6])
    hline(img, 27, 34, 18, W[5])
    hline(img, 35, 38, 18, W[4])

    # Recessed carved marble front apron (y=19..22)
    hline(img, 9, 28, 19, W[2])
    hline(img, 29, 38, 19, W[1])
    for yy in (20, 21):
        for xx in range(9, 39):
            if (xx - 11) % 4 == 0:
                col = W[1]
            elif (xx - 11) % 4 in (1, 2):
                col = W[5] if (xx < 26 and yy == 20) else (W[4] if xx < 32 else W[3])
            else:
                col = W[2]
            put(img, xx, yy, col)

    # Carved central apron keystone medallion (x=21..26, y=19..23)
    rect(draw, 21, 19, 26, 22, W[2])
    rect(draw, 22, 19, 25, 21, W[5])
    put(img, 22, 19, W[6])
    put(img, 23, 20, W[6])
    hline(img, 23, 25, 21, W[3])
    hline(img, 8, 39, 22, M_DARK)
    hline(img, 22, 25, 22, W[3])
    hline(img, 21, 26, 23, M_DARK)

    # 4. Long blue bolster laid along the back between the scrolls (x=10..37, y=5..13)
    hline(img, 11, 36, 5, B[0])
    for xx in range(10, 38):
        if xx in (10, 37):
            vline(img, xx, 6, 12, B[0])
            continue
        right_dim = 1 if xx >= 30 else 0
        put(img, xx, 6, B[4 - right_dim])
        put(img, xx, 7, B[5 - right_dim])
        put(img, xx, 8, B[5] if xx < 23 else B[4 - right_dim])
        put(img, xx, 9, B[3] if xx < 27 else B[2])
        put(img, xx, 10, B[3] if xx < 19 else B[2])
        put(img, xx, 11, B[2] if xx < 16 else B[1])
        put(img, xx, 12, B[1])
    hline(img, 11, 36, 13, B[0])

    # Bolster gathered pleats and stitched seam rings for cylindrical volume
    for sx in (16, 31):
        put(img, sx, 6, B[2])
        put(img, sx, 7, B[3])
        put(img, sx, 8, B[3] if sx == 16 else B[2])
        put(img, sx, 9, B[2])
        put(img, sx, 10, B[1])
        put(img, sx, 11, B[1])
    # End rosette pleats where bolster tucks against scrolls
    put(img, 11, 8, B[3])
    put(img, 11, 9, B[1])
    put(img, 12, 9, B[2])
    put(img, 36, 8, B[2])
    put(img, 36, 9, B[1])
    put(img, 35, 9, B[1])

    # 5. Solid marble scrolls rising at each end (left: x=2..10, right: x=37..45, y=4..22)
    scroll_spans = {
        4: (4, 9),
        5: (3, 10),
        6: (2, 10),
        7: (2, 10),
        8: (2, 10),
        9: (2, 10),
        10: (2, 10),
        11: (2, 10),
        12: (2, 10),
        13: (2, 10),
        14: (3, 10),
        15: (3, 10),
        16: (4, 10),
        17: (5, 10),
        18: (5, 9),
        19: (6, 9),
        20: (6, 9),
        21: (6, 9),
        22: (6, 9),
    }

    # Left scroll: 3/4 top barrel plane (y=4..8) + front spiral volute (y=9..22)
    for yy, (x1, x2) in scroll_spans.items():
        for xx in range(x1, x2 + 1):
            if yy == 4:
                put(img, xx, yy, W[0])
            elif yy == 22:
                put(img, xx, yy, M_DARK)
            elif xx == x1:
                put(img, xx, yy, W[0] if yy <= 14 else M_DARK)
            elif xx == x2:
                put(img, xx, yy, W[0] if yy <= 13 else (W[1] if yy <= 17 else M_DARK))
            elif yy <= 7:
                # Bright top cylindrical barrel of scroll
                put(img, xx, yy, W[6] if xx <= 7 else W[5])
            elif yy == 8:
                # Front upper bevel of scroll roll
                put(img, xx, yy, W[5] if xx <= 6 else W[4])
            else:
                # Base shading for scroll front cheek
                put(img, xx, yy, W[5] if xx <= 5 else (W[4] if xx <= 7 else W[3]))

    # Carve crisp volute spiral on front face of left scroll (x=3..9, y=9..15)
    left_spiral = [
        # Outer dark groove curling inward clockwise
        (4, 10, W[1]), (3, 11, W[1]), (3, 12, W[1]), (4, 13, W[0]),
        (5, 14, W[0]), (6, 14, W[0]), (7, 14, W[1]), (8, 13, W[0]),
        (8, 12, W[0]), (8, 11, W[1]), (7, 10, W[1]), (6, 10, W[1]),
        (5, 11, W[0]), (5, 12, W[0]),
        # Raised bright spiral ridge and central eye
        (4, 11, W[6]), (4, 12, W[6]), (5, 13, W[5]), (6, 13, W[5]),
        (7, 13, W[4]), (7, 12, W[5]), (7, 11, W[5]), (6, 11, W[6]),
        (6, 12, W[6]),
    ]
    for sx, sy, sc in left_spiral:
        put(img, sx, sy, sc)

    # Vertical flute highlight on left scroll neck (y=16..20)
    vline(img, 6, 16, 20, W[6])
    vline(img, 7, 16, 20, W[4])
    vline(img, 8, 16, 21, W[2])

    # Right scroll: mirrored geometry (rx = 47 - lx), shaded from top-left
    for yy, (lx1, lx2) in scroll_spans.items():
        x1, x2 = 47 - lx2, 47 - lx1
        for xx in range(x1, x2 + 1):
            if yy == 4:
                put(img, xx, yy, W[0])
            elif yy == 22:
                put(img, xx, yy, M_DARK)
            elif xx == x2:
                put(img, xx, yy, M_DARK)
            elif xx == x1:
                put(img, xx, yy, W[0] if yy <= 17 else W[1])
            elif yy <= 7:
                # 3/4 top barrel lit on left-top, shaded toward right edge
                put(img, xx, yy, W[6] if xx <= 40 else (W[5] if xx <= 42 else W[3]))
            elif yy == 8:
                put(img, xx, yy, W[5] if xx <= 41 else W[3])
            else:
                put(img, xx, yy, W[4] if xx <= 40 else (W[3] if xx <= 42 else W[2]))

    right_spiral = [
        (43, 10, W[1]), (44, 11, M_DARK), (44, 12, M_DARK), (43, 13, M_DARK),
        (42, 14, M_DARK), (41, 14, W[0]), (40, 14, W[1]), (39, 13, W[0]),
        (39, 12, W[0]), (39, 11, W[1]), (40, 10, W[1]), (41, 10, W[1]),
        (42, 11, W[0]), (42, 12, M_DARK),
        (43, 11, W[4]), (43, 12, W[3]), (42, 13, W[4]), (41, 13, W[5]),
        (40, 13, W[5]), (40, 12, W[6]), (40, 11, W[5]), (41, 11, W[5]),
        (41, 12, W[6]),
    ]
    for sx, sy, sc in right_spiral:
        put(img, sx, sy, sc)

    vline(img, 39, 16, 21, W[5])
    vline(img, 40, 16, 21, W[3])
    vline(img, 41, 17, 21, W[2])

    return img


def draw_silver_samovar() -> Image.Image:
    """id 'fa-court-silver-samovar': 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ST = PAL["steel"]            # ST[0]..ST[6] silver ramp
    SPEC = PAL["coolwhite"][5]   # Bright silver specular pinpoint
    B = PAL["blue"]              # B[0]..B[5] blue pedestal ramp
    BR = PAL["yellow"]           # BR[0]..BR[5] brass tap ramp
    SH = PAL["asphalt"]          # SH[0]..SH[2] opaque contact shadow

    cx = 15

    # 1. Soft opaque contact shadow under the square blue pedestal (y=43..46)
    hline(img, 5, 25, 43, SH[1])
    hline(img, 4, 26, 44, SH[1])
    hline(img, 4, 26, 45, SH[2])
    hline(img, 6, 24, 46, SH[2])
    rect(draw, 6, 44, 24, 45, SH[0])

    # 2. Square blue pedestal in 3/4 top-down perspective (y=32..44, x=5..25)
    # Top plane (y=32..37) slightly foreshortened from x=7..23 at back to x=6..24 at front
    hline(img, 7, 23, 32, B[0])
    for yy in range(33, 37):
        lx = 7 if yy <= 34 else 6
        rx = 23 if yy <= 34 else 24
        put(img, lx, yy, B[0])
        put(img, rx, yy, B[0])
        for xx in range(lx + 1, rx):
            if yy == 33 and xx <= 14:
                col = B[5]
            elif xx <= 15:
                col = B[4]
            else:
                col = B[3]
            put(img, xx, yy, col)

    # Cast shadow on pedestal top plane under and to bottom-right of silver base
    rect(draw, 10, 34, 21, 36, B[2])
    rect(draw, 12, 35, 20, 36, B[1])

    # Front lip highlight of square pedestal top plane (y=37)
    put(img, 6, 37, B[0])
    hline(img, 7, 15, 37, B[5])
    hline(img, 16, 23, 37, B[4])
    put(img, 24, 37, B[0])

    # Pedestal front face with recessed panel & stepped bottom plinth (y=38..44)
    for yy in range(38, 43):
        put(img, 6, yy, B[0])
        put(img, 24, yy, B[0])
        for xx in range(7, 24):
            if yy == 38:
                col = B[3] if xx <= 15 else B[2]
            elif yy in (39, 40, 41) and 9 <= xx <= 21:
                if xx == 9 or yy == 39:
                    col = B[1]
                elif xx == 21:
                    col = B[3]
                else:
                    col = B[2] if xx <= 15 else B[1]
            else:
                col = B[3] if xx <= 13 else B[2]
            put(img, xx, yy, col)

    # Stepped lower pedestal molding (y=42..44, x=5..25)
    put(img, 5, 42, B[0])
    hline(img, 6, 15, 42, B[4])
    hline(img, 16, 24, 42, B[3])
    put(img, 25, 42, B[0])

    put(img, 5, 43, B[0])
    hline(img, 6, 14, 43, B[3])
    hline(img, 15, 24, 43, B[1])
    put(img, 25, 43, B[0])
    hline(img, 5, 25, 44, B[0])

    # 3. Silver flared foot & stem resting centered on pedestal top plane (y=29..35)
    foot_rows = {
        29: 3,  # narrow neck
        30: 4,  # collar bead
        31: 3,  # lower waist
        32: 4,  # upper flare
        33: 5,  # mid flare
        34: 5,  # wide foot rim
    }
    for yy, hw in foot_rows.items():
        x1, x2 = cx - hw, cx + hw
        put(img, x1, yy, ST[0])
        put(img, x2, yy, ST[0])
        for xx in range(x1 + 1, x2):
            rel = (xx - cx) / max(1.0, float(hw))
            if rel < -0.35:
                col = SPEC if yy in (30, 33) else ST[6]
            elif rel < 0.0:
                col = ST[5]
            elif rel < 0.45:
                col = ST[3]
            else:
                col = ST[1] if yy != 30 else ST[2]
            put(img, xx, yy, col)
    hline(img, cx - 4, cx + 4, 35, ST[0])

    # 4. Two high loop handles (left: x=2..8, right: x=22..28, y=7..21)
    # Drawn before main urn body so joins tuck cleanly into shoulder and mid-wall
    left_handle_outer = [
        (4, 7), (5, 7), (6, 7),
        (3, 8), (7, 8),
        (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14),
        (3, 15), (3, 16), (4, 17), (4, 18), (5, 19), (6, 20), (7, 21),
    ]
    left_handle_core = [
        (4, 8, SPEC), (5, 8, ST[6]), (6, 8, ST[5]),
        (3, 9, SPEC), (4, 9, ST[5]), (7, 9, ST[5]),
        (3, 10, SPEC), (3, 11, ST[6]), (3, 12, ST[6]), (3, 13, ST[5]), (3, 14, ST[5]),
        (4, 15, ST[5]), (4, 16, ST[5]), (5, 17, ST[4]), (5, 18, ST[4]),
        (6, 19, ST[4]), (7, 20, ST[3]),
        (7, 10, ST[4]), (7, 11, ST[4]),
    ]
    left_handle_inner = [
        (5, 9), (6, 9),
        (4, 10), (6, 10),
        (4, 11), (6, 11),
        (4, 12), (4, 13), (4, 14),
        (5, 15), (5, 16), (6, 17), (6, 18), (7, 19),
    ]
    for hx, hy in left_handle_outer + left_handle_inner:
        put(img, hx, hy, ST[0])
    for hx, hy, hc in left_handle_core:
        put(img, hx, hy, hc)

    # Mirror right loop handle around cx=15 (rx = 30 - lx) with top-left lighting
    for hx, hy in left_handle_outer + left_handle_inner:
        put(img, 30 - hx, hy, ST[0])
    for hx, hy, _ in left_handle_core:
        rx = 30 - hx
        rcol = ST[5] if hy <= 9 else (ST[4] if hy <= 14 else ST[2])
        put(img, rx, hy, rcol)

    # 5. Tall silver urn body (y=11..28) & 3/4 stepped dome lid (y=7..15)
    urn_hw = {
        12: 7,
        13: 8,
        14: 8,
        15: 8,
        16: 8,
        17: 8,
        18: 7,
        19: 7,
        20: 7,
        21: 6,
        22: 6,
        23: 6,
        24: 5,
        25: 5,
        26: 5,
        27: 4,
        28: 4,
    }
    for yy, hw in urn_hw.items():
        x1, x2 = cx - hw, cx + hw
        put(img, x1, yy, ST[0])
        put(img, x2, yy, ST[0])
        for xx in range(x1 + 1, x2):
            dx = xx - cx
            norm = dx / float(hw)
            # Cylindrical metallic shading + subtle vertical fluting ribs
            flute_shift = 1 if (yy in range(17, 25) and dx in (-2, 1, 4)) else 0
            if norm < -0.68:
                idx = 4
            elif norm < -0.35:
                idx = 7 if yy <= 22 else 6  # 7 -> SPEC
            elif norm < -0.05:
                idx = 6 - flute_shift
            elif norm < 0.25:
                idx = 4 - flute_shift
            elif norm < 0.58:
                idx = 2 - min(1, flute_shift)
            elif norm < 0.78:
                idx = 1
            else:
                idx = 3  # Right-side metallic rim bounce light
            put(img, xx, yy, SPEC if idx == 7 else ST[idx])

    # 3/4 Top-down wide shoulder rim & stepped dome lid plane (y=7..15)
    for yy in range(7, 16):
        for xx in range(7, 24):
            # Outer lip ellipse centered at (15, 11.8), rx=8.0, ry=3.3
            d_outer = ((xx - 15.0) / 8.0) ** 2 + ((yy - 11.8) / 3.3) ** 2
            if d_outer <= 1.0:
                if d_outer > 0.76:
                    if yy >= 14:
                        col = ST[1] if xx >= 17 else ST[2]  # Crease separating top rim from front belly
                    elif xx == 7 or xx == 23 or yy == 8:
                        col = ST[0]
                    else:
                        col = SPEC if xx <= 13 else (ST[5] if xx <= 18 else ST[3])
                else:
                    # Inner domed lid top plane
                    d_dome = ((xx - 15.0) / 6.0) ** 2 + ((yy - 10.6) / 2.6) ** 2
                    if d_dome > 1.0:
                        col = ST[2] if xx >= 15 else ST[4]  # Recessed lid gutter
                    elif d_dome > 0.72:
                        col = ST[1] if yy >= 12 else ST[0]
                    else:
                        if xx <= 13 and yy <= 10:
                            col = SPEC
                        elif xx <= 15:
                            col = ST[6]
                        elif xx <= 18:
                            col = ST[4]
                        else:
                            col = ST[3]
                put(img, xx, yy, col)

    # Stepped silver chimney ring under crown knob (y=7..9, x=12..18)
    hline(img, 13, 17, 7, ST[0])
    put(img, 12, 8, ST[0])
    put(img, 13, 8, SPEC)
    put(img, 14, 8, ST[6])
    put(img, 15, 8, ST[5])
    put(img, 16, 8, ST[4])
    put(img, 17, 8, ST[2])
    put(img, 18, 8, ST[0])
    hline(img, 13, 17, 9, ST[1])

    # 6. Tiny 3-pronged crown-shaped lid knob (y=2..6, x=11..19)
    # Three crisp points at x=12, x=15 (tallest), x=18 with transparent V-notches
    put(img, 15, 2, ST[0])
    put(img, 12, 3, ST[0])
    put(img, 14, 3, ST[0])
    put(img, 15, 3, SPEC)
    put(img, 16, 3, ST[0])
    put(img, 18, 3, ST[0])

    crown_y4 = [
        (11, ST[0]), (12, SPEC), (13, ST[0]), (14, ST[5]), (15, ST[6]),
        (16, ST[4]), (17, ST[0]), (18, ST[5]), (19, ST[0]),
    ]
    for kx, kc in crown_y4:
        put(img, kx, 4, kc)

    crown_y5 = [
        (12, ST[0]), (13, ST[6]), (14, SPEC), (15, ST[5]),
        (16, ST[4]), (17, ST[2]), (18, ST[0]),
    ]
    for kx, kc in crown_y5:
        put(img, kx, 5, kc)

    crown_y6 = [(13, ST[0]), (14, ST[6]), (15, ST[4]), (16, ST[2]), (17, ST[0])]
    for kx, kc in crown_y6:
        put(img, kx, 6, kc)

    # 7. Brass tap projecting forward over the base (x=12..18, y=21..33)
    # Escutcheon plate on lower front urn wall (y=24..27)
    hline(img, 14, 16, 24, BR[0])
    for yy in (25, 26):
        put(img, 13, yy, BR[0])
        put(img, 14, yy, BR[4])
        put(img, 15, yy, BR[3])
        put(img, 16, yy, BR[2])
        put(img, 17, yy, BR[0])
    hline(img, 14, 16, 27, BR[0])

    # Tiny brass cross-key valve handle above tap (y=21..23, x=12..18)
    hline(img, 13, 17, 21, BR[0])
    put(img, 12, 22, BR[0])
    put(img, 13, 22, BR[5])
    put(img, 14, 22, BR[4])
    put(img, 15, 22, BR[5])
    put(img, 16, 22, BR[3])
    put(img, 17, 22, BR[2])
    put(img, 18, 22, BR[0])
    put(img, 13, 23, BR[0])
    put(img, 14, 23, BR[0])
    put(img, 15, 23, BR[3])
    put(img, 16, 23, BR[0])
    put(img, 17, 23, BR[0])

    # Projecting brass spout overhanging silver foot and blue pedestal top (y=27..33)
    for yy in range(27, 31):
        put(img, 14, yy, BR[0])
        put(img, 15, yy, BR[5] if yy <= 28 else BR[4])
        put(img, 16, yy, BR[3] if yy <= 28 else BR[2])
        put(img, 17, yy, BR[0])

    # Curved downward spout nozzle tip (y=31..33)
    put(img, 14, 31, BR[0])
    put(img, 15, 31, BR[4])
    put(img, 16, 31, BR[1])
    put(img, 17, 31, BR[0])

    put(img, 14, 32, BR[0])
    put(img, 15, 32, BR[3])
    put(img, 16, 32, BR[0])
    put(img, 15, 33, BR[0])

    return img


def draw_ruff_case() -> Image.Image:
    """id 'fa-court-ruff-case': 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    BG = PAL["maple"]            # BG[0]..BG[4] burgundy ramp
    BG_RED = PAL["red"][2]       # Rich crimson-burgundy mid highlight
    WD = PAL["wood"]             # WD[0]..WD[5] wooden bun feet ramp
    W = PAL["white"]             # W[0]..W[6] stiff white ruff ramp
    CW = PAL["coolwhite"]        # CW[0]..CW[2] cool shadow pleats
    INK = PAL["ink"]             # INK[0]..INK[1] dark central opening
    SH = PAL["asphalt"]          # SH[0]..SH[2] opaque contact shadow

    # 1. Soft opaque contact shadows under the three bun feet and case belly
    for fcx, fcy, rx, ry in ((5.5, 27.2, 3.3, 1.7), (25.5, 27.2, 3.3, 1.7), (15.5, 29.0, 3.8, 1.7)):
        for yy in range(25, 31):
            for xx in range(1, 31):
                d = ((xx - fcx) / rx) ** 2 + ((yy - fcy) / ry) ** 2
                if d <= 1.0:
                    put(img, xx, yy, SH[0] if d < 0.5 else SH[1])

    for yy in range(24, 29):
        for xx in range(5, 27):
            d = ((xx - 15.5) / 10.5) ** 2 + ((yy - 26.2) / 2.2) ** 2
            if d <= 1.0 and img.getpixel((xx, yy))[3] == 0:
                put(img, xx, yy, SH[2])

    # 2. Tipped burgundy lid rising open behind the case (y=1..14, x=5..26)
    def in_lid(px: int, py: int) -> bool:
        return ((px - 15.5) / 10.6) ** 2 + ((py - 8.0) / 6.9) ** 2 <= 1.0

    for yy in range(1, 16):
        for xx in range(4, 28):
            if not in_lid(xx, yy):
                continue
            is_edge = any(
                not in_lid(xx + dx, yy + dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put(img, xx, yy, BG[0])
                continue
            # Outer rim bevel visible along top-left arc vs concave velvet interior
            d_inner = ((xx - 15.9) / 9.1) ** 2 + ((yy - 8.6) / 5.7) ** 2
            if d_inner > 1.0:
                # Thick outer wooden/leather burgundy lid wall
                put(img, xx, yy, BG[4] if (xx + yy < 21) else BG[3])
            elif d_inner > 0.80:
                # Inner rim step shadow (top-left) and catchlight (bottom-right)
                put(img, xx, yy, BG[0] if (xx < 18 and yy < 9) else BG[4])
            else:
                # Concave burgundy lid interior shaded from top-left overhang
                shade_val = (xx - 15.5) * 0.08 + (yy - 8.0) * 0.14
                if shade_val < -0.35:
                    col = BG[1]
                elif shade_val < 0.15:
                    col = BG[2]
                elif shade_val < 0.55:
                    col = BG_RED
                else:
                    col = BG[3]
                put(img, xx, yy, col)

    # 3. Three plump wooden bun feet (left, right, and front-center)
    feet_specs = [
        (5.5, 25.8, 2.7, 2.2),   # Left bun foot
        (25.5, 25.8, 2.7, 2.2),  # Right bun foot
        (15.5, 27.6, 3.0, 2.3),  # Front-center bun foot
    ]
    for fcx, fcy, rx, ry in feet_specs:
        def in_foot(px: int, py: int) -> bool:
            return ((px - fcx) / rx) ** 2 + ((py - fcy) / ry) ** 2 <= 1.0

        for yy in range(int(fcy - ry - 1), int(fcy + ry + 2)):
            for xx in range(int(fcx - rx - 1), int(fcx + rx + 2)):
                if not in_foot(xx, yy):
                    continue
                edge = any(
                    not in_foot(xx + dx, yy + dy)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if edge:
                    put(img, xx, yy, WD[0])
                else:
                    nx = (xx - fcx) / rx
                    ny = (yy - fcy) / ry
                    lit = -0.65 * nx - 0.75 * ny
                    if lit > 0.35:
                        col = WD[5]
                    elif lit > 0.0:
                        col = WD[4]
                    elif lit > -0.35:
                        col = WD[3]
                    else:
                        col = WD[2] if fcx < 20 else WD[1]
                    put(img, xx, yy, col)

    # 4. Wide circular burgundy collar case body (x=2..29, y=10..26)
    def in_top_ellipse(px: int, py: int) -> bool:
        return ((px - 15.5) / 13.6) ** 2 + ((py - 15.4) / 5.5) ** 2 <= 1.0

    def in_bot_ellipse(px: int, py: int) -> bool:
        return ((px - 15.5) / 13.6) ** 2 + ((py - 20.4) / 5.5) ** 2 <= 1.0

    def in_drum(px: int, py: int) -> bool:
        if in_top_ellipse(px, py) or in_bot_ellipse(px, py):
            return True
        return 15.4 <= py <= 20.4 and abs(px - 15.5) <= 13.6

    for yy in range(9, 28):
        for xx in range(1, 31):
            if not in_drum(xx, yy):
                continue
            edge = any(
                not in_drum(xx + dx, yy + dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if edge:
                put(img, xx, yy, BG[0])
                continue

            if in_top_ellipse(xx, yy):
                # Open circular top plane of the burgundy case
                d_cavity = ((xx - 15.5) / 12.2) ** 2 + ((yy - 15.4) / 4.5) ** 2
                if d_cavity <= 1.0:
                    put(img, xx, yy, BG[0] if yy < 16 else BG[1])
                else:
                    # Exposed burgundy box lip around the ruff
                    if yy >= 16 and xx < 16:
                        put(img, xx, yy, BG[4])
                    elif xx < 21:
                        put(img, xx, yy, BG[3])
                    else:
                        put(img, xx, yy, BG[2])
            else:
                # Cylindrical front wall of circular burgundy case
                just_below_lip = in_top_ellipse(xx, yy - 1)
                nx = (xx - 15.5) / 13.6
                if just_below_lip:
                    put(img, xx, yy, BG[0] if nx > 0.45 else BG[1])
                else:
                    if nx < -0.68:
                        col = BG[3]
                    elif nx < -0.18:
                        col = BG[4]
                    elif nx < 0.18:
                        col = BG[3]
                    elif nx < 0.45:
                        col = BG_RED
                    elif nx < 0.74:
                        col = BG[2]
                    elif nx < 0.90:
                        col = BG[1]
                    else:
                        col = BG[2]  # Subtle right-edge cylinder bounce
                    put(img, xx, yy, col)

    # 5. Stiff white pleated ruff with a dark central opening (x=4..27, y=9..20)
    rcx, rcy = 15.5, 14.3
    num_pleats = 16

    def ruff_top_mask(px: int, py: int) -> bool:
        dx = (px - rcx) / 11.4
        dy = (py - rcy) / 4.8
        ang = math.atan2(dy, dx)
        scallop = 1.0 + 0.06 * math.cos(num_pleats * ang)
        r_outer = math.hypot(dx, dy) / scallop
        r_inner = math.hypot((px - rcx) / 4.6, (py - rcy) / 2.1)
        return r_outer <= 1.0 and r_inner >= 1.0

    def ruff_full_mask(px: int, py: int) -> bool:
        if ruff_top_mask(px, py):
            return True
        # 2px front pleated ribbon thickness on the front half of the ruff
        if py > rcy:
            if ruff_top_mask(px, py - 1) and not (((px - rcx) / 4.6) ** 2 + ((py - 1 - rcy) / 2.1) ** 2 < 1.35):
                return True
            if ruff_top_mask(px, py - 2) and py >= 18 and not (((px - rcx) / 4.6) ** 2 + ((py - 2 - rcy) / 2.1) ** 2 < 1.55):
                return True
        return False

    # Dark central opening first so the ruff's inner pleated collar frames it cleanly
    for yy in range(11, 18):
        for xx in range(10, 22):
            d_hole = ((xx - rcx) / 4.8) ** 2 + ((yy - rcy) / 2.3) ** 2
            if d_hole <= 1.0:
                if yy <= 13:
                    # Back inner pleated neckband wall casting shadow into opening
                    stripe = int(round(xx)) % 2 == 0
                    put(img, xx, yy, W[2] if (stripe and xx < 16) else (W[0] if stripe else CW[0]))
                else:
                    # Deep dark central neck opening
                    put(img, xx, yy, INK[0] if (xx < 17 and yy <= 15) else INK[1])

    # Render radial figure-eight pleats across the stiff white ruff
    for yy in range(8, 22):
        for xx in range(3, 29):
            if not ruff_full_mask(xx, yy):
                continue
            edge = any(
                not ruff_full_mask(xx + dx, yy + dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            dx = (xx - rcx) / 11.4
            dy = (yy - rcy) / 4.8
            ang = math.atan2(dy, dx)
            phase = math.cos(num_pleats * ang)
            global_lit = -0.55 * dx - 0.80 * dy

            if edge:
                put(img, xx, yy, W[0] if global_lit >= -0.1 else CW[0])
                continue

            if ruff_top_mask(xx, yy):
                # Top pleated plane of ruff
                if phase > 0.25:
                    col = W[6] if global_lit > -0.15 else W[5]
                elif phase > -0.25:
                    col = W[4] if global_lit > -0.1 else W[3]
                else:
                    col = CW[1] if global_lit > 0.0 else W[1]
                put(img, xx, yy, col)
            else:
                # Front vertical figure-eight loop pockets
                if phase > 0.15:
                    col = W[5] if xx < 18 else W[4]
                elif phase > -0.25:
                    col = W[2]
                else:
                    col = CW[0] if xx >= 17 else W[0]
                put(img, xx, yy, col)

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-marble-bolster", (48, 32), draw_marble_bolster()),
        ("fa-court-silver-samovar", (32, 48), draw_silver_samovar()),
        ("fa-court-ruff-case", (32, 32), draw_ruff_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()