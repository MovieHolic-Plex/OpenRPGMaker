import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(color) for shades in PALETTE.values() for color in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_knotted_linen_dye_bundle() -> Image.Image:
    """32x16: A fat roll of saffron linen on its side, pinched into three bulges
    by dark ties with broad white resist bands across the front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Opaque ground contact shadow
    hline(img, 3, 28, 14, c("asphalt", 1))
    hline(img, 4, 9, 14, c("asphalt", 0))
    hline(img, 13, 18, 14, c("asphalt", 0))
    hline(img, 23, 27, 14, c("asphalt", 0))
    hline(img, 9, 12, 12, c("asphalt", 0))
    hline(img, 19, 22, 12, c("asphalt", 0))
    hline(img, 9, 12, 13, c("asphalt", 0))
    hline(img, 19, 22, 13, c("asphalt", 0))
    hline(img, 5, 8, 15, c("asphalt", 1))
    hline(img, 14, 17, 15, c("asphalt", 1))
    hline(img, 23, 26, 15, c("asphalt", 1))

    # Column top/bottom bounds for the 3-bulge pinched cylinder silhouette
    col_bounds = {
        1: (5, 10),
        2: (3, 12),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (3, 12),
        10: (4, 11),
        11: (4, 11),
        12: (3, 12),
        13: (2, 13),
        14: (2, 13),
        15: (2, 13),
        16: (2, 13),
        17: (2, 13),
        18: (2, 13),
        19: (3, 12),
        20: (4, 11),
        21: (4, 11),
        22: (3, 12),
        23: (2, 13),
        24: (2, 13),
        25: (2, 13),
        26: (2, 13),
        27: (2, 13),
        28: (3, 12),
        29: (4, 11),
        30: (6, 9),
    }

    def is_white_band(x: int, y: int) -> bool:
        # Three broad white resist bands curving across the top plane and convex front belly
        if y <= 4 or y >= 11:
            return (5 <= x <= 7) or (14 <= x <= 17) or (24 <= x <= 26)
        return (6 <= x <= 8) or (14 <= x <= 17) or (25 <= x <= 27)

    # Fill base saffron linen and broad white resist bands with 3/4 cylindrical shading
    for x, (yt, yb) in col_bounds.items():
        if x in (10, 11, 20, 21):
            continue
        for y in range(yt, yb + 1):
            wb = is_white_band(x, y)
            if y == yt or y == yb:
                px(img, x, y, c("white", 0) if wb else c("orange", 0))
            elif wb:
                # Top plane (y=3..5) vs rounded front face (y=6..12)
                if y == 3:
                    px(img, x, y, c("white", 6))
                elif y == 4:
                    px(img, x, y, c("white", 6) if x < 24 else c("white", 5))
                elif y == 5:
                    px(img, x, y, c("white", 5))
                elif y in (6, 7):
                    px(img, x, y, c("white", 4))
                elif y in (8, 9):
                    px(img, x, y, c("white", 3))
                elif y in (10, 11):
                    px(img, x, y, c("white", 2))
                else:
                    px(img, x, y, c("white", 1))
            else:
                # Rich saffron linen with top-left illumination
                if y == 3:
                    px(img, x, y, c("yellow", 4) if x < 22 else c("orange", 5))
                elif y == 4:
                    px(img, x, y, c("orange", 5) if x < 23 else c("orange", 4))
                elif y == 5:
                    px(img, x, y, c("orange", 4))
                elif y in (6, 7, 8):
                    px(img, x, y, c("orange", 3))
                elif y in (9, 10):
                    px(img, x, y, c("orange", 2))
                else:
                    px(img, x, y, c("orange", 1))

    # Left 3/4 rolled spiral linen end face (x=1..4) showing coiled layers
    vline(img, 1, 5, 10, c("orange", 0))
    px(img, 2, 3, c("orange", 0))
    px(img, 2, 4, c("orange", 0))
    px(img, 2, 11, c("orange", 0))
    px(img, 2, 12, c("orange", 0))
    px(img, 2, 5, c("orange", 4))
    px(img, 2, 6, c("orange", 4))
    px(img, 2, 7, c("orange", 1))
    px(img, 2, 8, c("yellow", 4))
    px(img, 2, 9, c("orange", 3))
    px(img, 2, 10, c("orange", 2))
    px(img, 3, 4, c("orange", 5))
    px(img, 3, 5, c("orange", 4))
    px(img, 3, 6, c("orange", 1))
    px(img, 3, 7, c("orange", 1))
    px(img, 3, 8, c("orange", 4))
    px(img, 3, 9, c("orange", 1))
    px(img, 3, 10, c("orange", 2))
    px(img, 3, 11, c("orange", 1))
    vline(img, 4, 6, 10, c("orange", 2))
    px(img, 4, 5, c("orange", 4))
    px(img, 4, 7, c("orange", 1))

    # Fabric tension folds and resist-band edge creases converging into the ties
    for fx in (8, 9):
        px(img, fx, 6, c("orange", 2))
        px(img, fx, 7, c("orange", 4))
        px(img, fx, 9, c("orange", 1))
    for fx in (12, 13):
        px(img, fx, 6, c("orange", 4))
        px(img, fx, 7, c("orange", 2))
        px(img, fx, 9, c("orange", 1))
    for fx in (18, 19):
        px(img, fx, 6, c("orange", 2))
        px(img, fx, 7, c("orange", 4))
        px(img, fx, 9, c("orange", 1))
    for fx in (22, 23):
        px(img, fx, 6, c("orange", 4))
        px(img, fx, 7, c("orange", 2))
        px(img, fx, 9, c("orange", 1))

    # Subtle linen cloth crease texture inside the broad white resist bands
    px(img, 7, 7, c("white", 3))
    px(img, 6, 9, c("white", 2))
    px(img, 15, 6, c("white", 5))
    px(img, 16, 8, c("white", 2))
    px(img, 15, 10, c("white", 1))
    px(img, 26, 7, c("white", 3))
    px(img, 25, 9, c("white", 2))

    # Right end gathered dark cord cinch and tucked saffron tip (x=29..30)
    vline(img, 29, 4, 11, c("darkwood", 0))
    px(img, 29, 5, c("darkwood", 4))
    px(img, 29, 6, c("darkwood", 3))
    px(img, 29, 7, c("darkwood", 3))
    px(img, 29, 8, c("darkwood", 2))
    px(img, 29, 9, c("darkwood", 1))
    px(img, 29, 10, c("darkwood", 1))
    px(img, 28, 4, c("darkwood", 0))
    px(img, 29, 3, c("darkwood", 0))
    px(img, 30, 6, c("orange", 0))
    px(img, 30, 7, c("orange", 3))
    px(img, 30, 8, c("orange", 1))
    px(img, 30, 9, c("orange", 0))

    # Two tight pinching dark cord ties (x=10..11 and x=20..21) with top-front knots
    for tx in (10, 20):
        # Double-wrapped pinching cord body
        px(img, tx, 4, c("darkwood", 5))
        px(img, tx + 1, 4, c("darkwood", 3))
        px(img, tx, 5, c("darkwood", 4))
        px(img, tx + 1, 5, c("darkwood", 3))
        px(img, tx, 6, c("darkwood", 4))
        px(img, tx + 1, 6, c("darkwood", 2))
        px(img, tx, 7, c("darkwood", 3))
        px(img, tx + 1, 7, c("darkwood", 2))
        px(img, tx, 8, c("darkwood", 3))
        px(img, tx + 1, 8, c("darkwood", 1))
        px(img, tx, 9, c("darkwood", 2))
        px(img, tx + 1, 9, c("darkwood", 1))
        px(img, tx, 10, c("darkwood", 1))
        px(img, tx + 1, 10, c("darkwood", 0))
        px(img, tx, 11, c("darkwood", 0))
        px(img, tx + 1, 11, c("darkwood", 0))

        # Tied knot and short cord ears at top of each tie (y=1..3)
        px(img, tx - 1, 1, c("darkwood", 0))
        px(img, tx, 1, c("darkwood", 0))
        px(img, tx + 1, 1, c("darkwood", 0))
        px(img, tx + 2, 1, c("darkwood", 0))
        px(img, tx - 1, 2, c("darkwood", 4))
        px(img, tx, 2, c("darkwood", 5))
        px(img, tx + 1, 2, c("darkwood", 3))
        px(img, tx + 2, 2, c("darkwood", 1))
        px(img, tx - 1, 3, c("darkwood", 0))
        px(img, tx, 3, c("darkwood", 4))
        px(img, tx + 1, 3, c("darkwood", 2))
        px(img, tx + 2, 3, c("darkwood", 0))

    return img


def draw_potion_sand_timer_pot() -> Image.Image:
    """32x32: A broad green mixing pot stands on three clay feet, with an hourglass
    seated in a deep notch at the rear rim and pale glaze dripping down the belly."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow (opaque dark ramp pixels)
    shadow_spans = {
        26: (7, 24),
        27: (5, 26),
        28: (4, 27),
        29: (6, 25),
        30: (10, 21),
        31: (13, 18),
    }
    for sy, (sx1, sx2) in shadow_spans.items():
        hline(img, sx1, sx2, sy, c("asphalt", 1))
        if sx2 - sx1 >= 4:
            hline(img, sx1 + 2, sx2 - 2, sy, c("asphalt", 0))

    # 2. Left and right terracotta clay feet (120-deg tripod geometry)
    def draw_clay_foot(x1: int, y1: int, x2: int, y2: int, is_right: bool) -> None:
        for fy in range(y1, y2 + 1):
            for fx in range(x1, x2 + 1):
                if (fx in (x1, x2) and fy in (y1, y2)):
                    continue
                is_edge = (
                    fx == x1
                    or fx == x2
                    or fy == y1
                    or fy == y2
                    or (fx in (x1 + 1, x2 - 1) and fy in (y1, y2))
                )
                if is_edge:
                    px(img, fx, fy, c("brick", 0))
                else:
                    if not is_right:
                        if fx <= x1 + 1 and fy <= y1 + 2:
                            px(img, fx, fy, c("brick", 6))
                        elif fx <= x1 + 2 and fy <= y2 - 1:
                            px(img, fx, fy, c("brick", 5))
                        elif fy == y2 - 1 or fx == x2 - 1:
                            px(img, fx, fy, c("brick", 2))
                        else:
                            px(img, fx, fy, c("brick", 4))
                    else:
                        if fx <= x1 + 1 and fy <= y1 + 2:
                            px(img, fx, fy, c("brick", 4))
                        elif fx <= x1 + 2 and fy <= y2 - 1:
                            px(img, fx, fy, c("brick", 3))
                        else:
                            px(img, fx, fy, c("brick", 2))

    draw_clay_foot(3, 23, 8, 28, is_right=False)
    draw_clay_foot(23, 23, 28, 28, is_right=True)

    # 3. Broad green mixing pot belly and 3/4 elliptical opening
    belly_spans = {
        9: (9, 22),
        10: (6, 25),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (3, 28),
        15: (3, 28),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (3, 28),
        23: (4, 27),
        24: (5, 26),
        25: (7, 24),
        26: (10, 21),
    }

    for y, (x1, x2) in belly_spans.items():
        for x in range(x1, x2 + 1):
            prev_span = belly_spans.get(y - 1)
            next_span = belly_spans.get(y + 1)
            is_outline = (
                x == x1
                or x == x2
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_outline:
                px(img, x, y, c("green", 0))
            else:
                # Spherical top-left illumination on broad ceramic belly
                dx = (x - 10.5) / 14.0
                dy = (y - 18.0) / 8.0
                d = math.sqrt(dx * dx + dy * dy)
                if d < 0.30:
                    px(img, x, y, c("green", 5))
                elif d < 0.62:
                    px(img, x, y, c("green", 4))
                elif d < 1.02:
                    px(img, x, y, c("green", 3))
                elif d < 1.32:
                    px(img, x, y, c("green", 2))
                else:
                    px(img, x, y, c("green", 1))

    # Rolled ceramic rim and 3/4 elliptical pot opening (y=9..18)
    rim_outer = {
        9: (9, 22),
        10: (6, 25),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (5, 26),
        16: (6, 25),
        17: (9, 22),
    }
    rim_inner = {
        11: (9, 22),
        12: (7, 24),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (10, 21),
    }

    # Paint rolled rim top plane and under-lip crease
    for y, (rx1, rx2) in rim_outer.items():
        for x in range(rx1, rx2 + 1):
            if x == rx1 or x == rx2 or y == 9:
                px(img, x, y, c("green", 0))
            elif y == 17:
                px(img, x, y, c("green", 4) if x < 17 else c("green", 3))
            else:
                px(img, x, y, c("green", 5) if x < 14 else (c("green", 4) if x < 21 else c("green", 3)))

    # Under-rim shadow separating thick lip from belly
    hline(img, 5, 8, 17, c("green", 1))
    hline(img, 23, 26, 17, c("green", 1))
    hline(img, 8, 23, 18, c("green", 2))
    hline(img, 11, 20, 18, c("green", 1))

    # Inner dark ceramic wall & simmering teal potion inside the mixing pot
    for y, (ix1, ix2) in rim_inner.items():
        for x in range(ix1, ix2 + 1):
            if y == 11:
                px(img, x, y, c("green", 0))
            elif y == 12:
                px(img, x, y, c("green", 1) if ix1 + 1 <= x <= ix2 - 1 else c("green", 0))
            else:
                # Simmering herbal potion surface
                if x == ix1 or x == ix2:
                    px(img, x, y, c("teal", 0))
                elif y == 13:
                    px(img, x, y, c("teal", 2) if x < 19 else c("teal", 1))
                elif y == 14:
                    px(img, x, y, c("teal", 3) if 9 <= x <= 20 else c("teal", 2))
                elif y == 15:
                    px(img, x, y, c("teal", 3) if 9 <= x <= 18 else c("teal", 2))
                else:
                    px(img, x, y, c("teal", 1))

    # Swirling potion highlights & tiny bubbles in the front opening
    hline(img, 9, 13, 14, c("teal", 4))
    px(img, 10, 14, c("teal", 5))
    hline(img, 15, 19, 15, c("teal", 4))
    px(img, 17, 15, c("teal", 5))
    px(img, 21, 14, c("teal", 4))
    px(img, 8, 15, c("teal", 4))

    # 4. Deep U-shaped notch carved into the rear rim (x=11..20, y=9..13)
    # Flanking ceramic notch shoulders gripping the hourglass
    for ny in range(9, 14):
        # Left shoulder wall (x=9..10)
        px(img, 9, ny, c("green", 0) if ny == 9 else c("green", 4))
        px(img, 10, ny, c("green", 0))
        # Right shoulder wall (x=21..22)
        px(img, 21, ny, c("green", 0))
        px(img, 22, ny, c("green", 0) if ny == 9 else c("green", 3))
    px(img, 9, 10, c("green", 5))
    px(img, 22, 10, c("green", 4))
    # Notch floor cradle inside rear wall at y=14
    hline(img, 11, 20, 14, c("green", 0))

    # 5. Hourglass (sand timer) seated inside the deep rear-rim notch (x=11..20, y=1..13)
    # Top wooden cap in 3/4 view (y=1..3)
    hline(img, 12, 19, 1, c("wood", 0))
    px(img, 11, 2, c("wood", 0))
    hline(img, 12, 14, 2, c("wood", 6))
    hline(img, 15, 17, 2, c("wood", 5))
    hline(img, 18, 19, 2, c("wood", 4))
    px(img, 20, 2, c("wood", 0))

    px(img, 11, 3, c("wood", 0))
    hline(img, 12, 14, 3, c("wood", 4))
    hline(img, 15, 17, 3, c("wood", 3))
    hline(img, 18, 19, 3, c("wood", 2))
    px(img, 20, 3, c("wood", 0))

    # Hourglass vertical frame rods (x=11 and x=20, y=4..12)
    for hy in range(4, 13):
        px(img, 11, hy, c("wood", 4) if hy < 8 else (c("wood", 3) if hy < 11 else c("wood", 1)))
        px(img, 20, hy, c("wood", 1) if hy < 8 else c("wood", 0))

    # Upper glass bulb (y=4..7) with top-left glint and funneling sand
    # y=4
    px(img, 12, 4, c("glass", 0))
    px(img, 13, 4, c("glass", 6))
    px(img, 14, 4, c("glass", 5))
    hline(img, 15, 17, 4, c("glass", 3))
    px(img, 18, 4, c("glass", 2))
    px(img, 19, 4, c("glass", 0))
    # y=5
    px(img, 12, 5, c("glass", 0))
    px(img, 13, 5, c("glass", 6))
    px(img, 14, 5, c("glass", 4))
    hline(img, 15, 16, 5, c("glass", 3))
    hline(img, 17, 18, 5, c("glass", 2))
    px(img, 19, 5, c("glass", 0))
    # y=6 (remaining golden sand in upper bulb)
    px(img, 12, 6, c("glass", 1))
    px(img, 13, 6, c("glass", 0))
    px(img, 14, 6, c("straw", 5))
    px(img, 15, 6, c("straw", 4))
    px(img, 16, 6, c("straw", 3))
    px(img, 17, 6, c("straw", 2))
    px(img, 18, 6, c("glass", 0))
    px(img, 19, 6, c("glass", 1))
    # y=7 (taper to waist)
    px(img, 14, 7, c("glass", 0))
    px(img, 15, 7, c("straw", 5))
    px(img, 16, 7, c("straw", 3))
    px(img, 17, 7, c("glass", 0))

    # Pinched waist (y=8) with falling sand trickle
    px(img, 14, 8, c("glass", 0))
    px(img, 15, 8, c("straw", 5))
    px(img, 16, 8, c("glass", 4))
    px(img, 17, 8, c("glass", 0))

    # Lower glass bulb seated in rear-rim notch (y=9..12) with sand cone
    # y=9
    px(img, 13, 9, c("glass", 0))
    px(img, 14, 9, c("glass", 6))
    px(img, 15, 9, c("straw", 4))
    px(img, 16, 9, c("glass", 4))
    px(img, 17, 9, c("glass", 2))
    px(img, 18, 9, c("glass", 0))
    # y=10
    px(img, 12, 10, c("glass", 0))
    px(img, 13, 10, c("glass", 5))
    px(img, 14, 10, c("glass", 3))
    px(img, 15, 10, c("straw", 5))
    px(img, 16, 10, c("straw", 4))
    px(img, 17, 10, c("glass", 2))
    px(img, 18, 10, c("glass", 1))
    px(img, 19, 10, c("glass", 0))
    # y=11
    px(img, 12, 11, c("glass", 0))
    px(img, 13, 11, c("glass", 4))
    px(img, 14, 11, c("straw", 5))
    px(img, 15, 11, c("straw", 4))
    px(img, 16, 11, c("straw", 3))
    px(img, 17, 11, c("straw", 2))
    px(img, 18, 11, c("glass", 1))
    px(img, 19, 11, c("glass", 0))
    # y=12
    px(img, 12, 12, c("glass", 0))
    px(img, 13, 12, c("straw", 5))
    px(img, 14, 12, c("straw", 5))
    px(img, 15, 12, c("straw", 4))
    px(img, 16, 12, c("straw", 3))
    px(img, 17, 12, c("straw", 2))
    px(img, 18, 12, c("straw", 1))
    px(img, 19, 12, c("glass", 0))

    # Bottom wooden base seated inside notch (y=13)
    px(img, 11, 13, c("wood", 0))
    hline(img, 12, 14, 13, c("wood", 4))
    hline(img, 15, 17, 13, c("wood", 3))
    hline(img, 18, 19, 13, c("wood", 2))
    px(img, 20, 13, c("wood", 0))

    # 6. Thick pale glaze pooling over front/side rim and dripping down the green belly
    # Rim glaze bands
    hline(img, 5, 12, 16, c("cream", 5))
    hline(img, 6, 11, 17, c("cream", 6))
    hline(img, 14, 21, 17, c("cream", 5))
    hline(img, 14, 21, 18, c("cream", 4))
    hline(img, 23, 25, 16, c("cream", 4))
    hline(img, 23, 25, 17, c("cream", 3))

    # Drip 1 (far left: x=5..6, y=17..21)
    for dy in range(17, 21):
        px(img, 5, dy, c("cream", 5))
        px(img, 6, dy, c("cream", 4))
    px(img, 5, 20, c("cream", 6))
    hline(img, 5, 6, 21, c("cream", 1))

    # Drip 2 (plump left-front drip: x=8..11, y=18..24)
    for dy in range(18, 23):
        px(img, 8, dy, c("cream", 5))
        px(img, 9, dy, c("cream", 6) if dy in (21, 22) else c("cream", 5))
        px(img, 10, dy, c("cream", 4))
        px(img, 11, dy, c("cream", 1) if dy >= 20 else c("cream", 3))
    px(img, 9, 23, c("cream", 5))
    px(img, 10, 23, c("cream", 3))
    px(img, 8, 23, c("cream", 1))
    px(img, 11, 23, c("cream", 1))
    hline(img, 9, 10, 24, c("cream", 0))

    # Drip 3 (center drip: x=14..16, y=18..22)
    for dy in range(18, 21):
        px(img, 14, dy, c("cream", 5))
        px(img, 15, dy, c("cream", 4))
        px(img, 16, dy, c("cream", 2))
    px(img, 14, 20, c("cream", 6))
    px(img, 14, 21, c("cream", 1))
    px(img, 15, 21, c("cream", 4))
    px(img, 16, 21, c("cream", 1))
    px(img, 15, 22, c("cream", 0))

    # Drip 4 (plump right-center drip: x=18..20, y=18..23)
    for dy in range(18, 23):
        px(img, 18, dy, c("cream", 5) if dy >= 21 else c("cream", 4))
        px(img, 19, dy, c("cream", 4) if dy < 21 else c("cream", 3))
        px(img, 20, dy, c("cream", 2) if dy < 21 else c("cream", 1))
    px(img, 18, 21, c("cream", 6))
    px(img, 18, 23, c("cream", 0))
    px(img, 19, 23, c("cream", 0))

    # Drip 5 (right drip: x=23..24, y=18..21)
    for dy in range(18, 21):
        px(img, 23, dy, c("cream", 4))
        px(img, 24, dy, c("cream", 2))
    hline(img, 23, 24, 21, c("cream", 1))

    # 7. Front-center terracotta clay foot planted prominently in foreground
    draw_clay_foot(13, 25, 18, 30, is_right=False)

    return img


def draw_split_coconut_charcoal() -> Image.Image:
    """32x16: Three charred coconut halves lie nested on the ground, with chunky
    black rims around silver-gray hollows and a strip of brown husk on the front shell."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Ground contact shadows under the three nested shells
    hline(img, 3, 11, 11, c("asphalt", 0))
    hline(img, 4, 10, 12, c("asphalt", 1))
    hline(img, 10, 19, 13, c("asphalt", 0))
    hline(img, 11, 18, 14, c("asphalt", 1))
    hline(img, 17, 29, 14, c("asphalt", 0))
    hline(img, 18, 27, 15, c("asphalt", 1))

    def draw_coconut_half(ox: int, oy: int, width: int) -> None:
        """Draws one 3/4 top-down charred coconut half-shell with a chunky 2px black rim
        and a concave silver-gray hollow."""
        # Exterior bowl body spans oy+3 .. oy+10
        wall_rows = [
            (2, width - 3),  # oy + 0: rear rim top outline
            (1, width - 2),  # oy + 1: rear rim flat top
            (0, width - 1),  # oy + 2: upper hollow
            (0, width - 1),  # oy + 3: mid hollow
            (0, width - 1),  # oy + 4: lower hollow
            (0, width - 1),  # oy + 5: front rim top face + side walls
            (0, width - 1),  # oy + 6: upper front wall
            (1, width - 2),  # oy + 7: mid front wall
            (2, width - 3),  # oy + 8: lower front wall
            (4, width - 5),  # oy + 9: bottom charred base
        ]
        for ry, (lx, rx) in enumerate(wall_rows):
            y = oy + ry
            for rx_col in range(lx, rx + 1):
                x = ox + rx_col
                is_side_edge = (rx_col == lx or rx_col == rx)
                if ry == 0 or ry == 9 or is_side_edge:
                    px(img, x, y, c("kuro", 0))
                elif ry == 1:
                    # Chunky 2px rear rim top face
                    px(img, x, y, c("kuro", 3) if rx_col < width // 2 + 1 else c("kuro", 2))
                elif ry in (2, 3, 4):
                    # 2px chunky side rims around concave silver-gray hollow
                    if rx_col == lx + 1:
                        px(img, x, y, c("kuro", 3) if ry < 4 else c("kuro", 2))
                    elif rx_col == rx - 1:
                        px(img, x, y, c("kuro", 2) if ry == 2 else c("kuro", 1))
                    else:
                        # Concave silver-gray interior bowl (shaded top-left, lit bottom-right)
                        frac = (rx_col - (lx + 2)) / max(1, (rx - 2) - (lx + 2))
                        if ry == 2:
                            if frac < 0.45:
                                px(img, x, y, c("kuro", 4))
                            elif frac < 0.78:
                                px(img, x, y, c("kuro", 5))
                            else:
                                px(img, x, y, c("kuro", 6))
                        elif ry == 3:
                            if frac < 0.25:
                                px(img, x, y, c("kuro", 4))
                            elif frac < 0.55:
                                px(img, x, y, c("kuro", 6))
                            else:
                                px(img, x, y, c("kuro", 7))
                        else:
                            if frac < 0.22:
                                px(img, x, y, c("kuro", 5))
                            elif frac < 0.60:
                                px(img, x, y, c("kuro", 7))
                            else:
                                px(img, x, y, c("steel", 6))
                elif ry == 5:
                    # Chunky front rim flat top lip
                    if rx_col < width // 2:
                        px(img, x, y, c("kuro", 3))
                    elif rx_col < width - 3:
                        px(img, x, y, c("kuro", 2))
                    else:
                        px(img, x, y, c("kuro", 1))
                else:
                    # Charred black outer shell wall
                    if ry == 6 and lx + 2 <= rx_col <= rx - 2:
                        px(img, x, y, c("kuro", 0) if rx_col > width // 2 else c("kuro", 1))
                    elif rx_col < lx + 4 and ry <= 8:
                        px(img, x, y, c("kuro", 2))
                    else:
                        px(img, x, y, c("kuro", 1))

        # Rough fractured charcoal glint on left wall and rim chip
        px(img, ox + 2, oy + 7, c("kuro", 3))
        px(img, ox + 4, oy + 1, c("kuro", 4))

    # 1. Rear-left charred coconut half (x=1..14, y=1..10)
    draw_coconut_half(ox=1, oy=1, width=14)

    # Nesting shadow cast inside Shell 1's silver-gray hollow by Shell 2
    vline(img, 7, 3, 5, c("kuro", 4))
    px(img, 8, 3, c("kuro", 3))

    # 2. Middle charred coconut half nested partway inside Shell 1 (x=8..22, y=2..11)
    draw_coconut_half(ox=8, oy=2, width=15)
    # Extra lower belly roundness for middle shell at y=12
    hline(img, 12, 18, 12, c("kuro", 0))
    hline(img, 13, 17, 11, c("kuro", 1))

    # Nesting shadow cast inside Shell 2's silver-gray hollow by Shell 3
    vline(img, 14, 4, 6, c("kuro", 4))
    px(img, 15, 4, c("kuro", 3))

    # 3. Front charred coconut half nested partway inside Shell 2 (x=15..30, y=3..13)
    draw_coconut_half(ox=15, oy=3, width=16)
    # Extra chunky front belly roundness on front shell (y=12..13)
    hline(img, 17, 28, 12, c("kuro", 1))
    px(img, 17, 12, c("kuro", 0))
    px(img, 28, 12, c("kuro", 0))
    hline(img, 19, 26, 13, c("kuro", 0))

    # Deepen front shell's concave silver-gray hollow for strong 1x readability
    hline(img, 18, 27, 8, c("kuro", 7))
    hline(img, 24, 27, 8, c("steel", 6))
    hline(img, 17, 21, 9, c("kuro", 3))
    hline(img, 22, 26, 9, c("kuro", 2))
    hline(img, 27, 28, 9, c("kuro", 1))

    # Strip of fibrous brown husk clinging across the front shell (x=17..27, y=10..12)
    # Dark husk border separating husk fibers from charred black shell
    hline(img, 18, 26, 10, c("wood", 0))
    px(img, 17, 11, c("wood", 0))
    px(img, 27, 11, c("wood", 0))
    hline(img, 18, 26, 12, c("wood", 0))

    # Fibrous brown husk strands with top-left lighting
    px(img, 19, 10, c("wood", 6))
    px(img, 20, 10, c("wood", 5))
    px(img, 21, 10, c("wood", 4))
    px(img, 23, 10, c("wood", 4))
    px(img, 24, 10, c("wood", 3))

    px(img, 18, 11, c("wood", 6))
    px(img, 19, 11, c("wood", 5))
    px(img, 20, 11, c("wood", 6))
    px(img, 21, 11, c("wood", 4))
    px(img, 22, 11, c("wood", 5))
    px(img, 23, 11, c("wood", 3))
    px(img, 24, 11, c("wood", 4))
    px(img, 25, 11, c("wood", 2))
    px(img, 26, 11, c("wood", 1))

    px(img, 19, 12, c("wood", 4))
    px(img, 20, 12, c("wood", 3))
    px(img, 21, 12, c("wood", 4))
    px(img, 22, 12, c("wood", 2))
    px(img, 23, 12, c("wood", 3))
    px(img, 24, 12, c("wood", 1))

    return img


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-knotted-linen-dye-bundle", (32, 16), draw_knotted_linen_dye_bundle()),
        ("fa-potion-sand-timer-pot", (32, 32), draw_potion_sand_timer_pot()),
        ("fa-split-coconut-charcoal", (32, 16), draw_split_coconut_charcoal()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()