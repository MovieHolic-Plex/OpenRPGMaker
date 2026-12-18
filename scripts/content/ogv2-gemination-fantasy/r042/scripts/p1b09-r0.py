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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def draw_twist_jug() -> Image.Image:
    """
    fa-market-twist-jug: 32x32 px.
    A squat purple-glazed juice jug has two hollow necks that join beneath one cork,
    leaving a large teardrop opening above its broad belly.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # Purple glaze ramp constructed from locked palette shades
    p_out = PAL["ink"][0]       # #1a1226 darkest purple outline
    p_shd = PAL["ink"][1]       # #2b203f deep purple shadow
    p_bnc = PAL["ink"][2]       # #3d2f52 cool purple bounce light
    p_drk = PAL["rooftile"][1]  # #562945 rich dark grape
    p_mid = PAL["pink"][1]      # #6a3050 medium berry purple
    p_brt = PAL["pink"][2]      # #984c6a lit purple glaze
    p_hgl = PAL["pink"][3]      # #c47088 bright shoulder glaze
    p_spc = PAL["pink"][4]      # #e09aa8 upper highlight
    p_wet = PAL["pink"][5]      # #f4c8cc specular wet dot

    cork = PAL["cedar"]
    shd_outer = PAL["pavement"][0]
    shd_inner = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow beneath squat belly
    draw.ellipse([5, 27, 26, 30], fill=shd_outer)
    draw.ellipse([7, 28, 24, 30], fill=shd_inner)

    # 2. Squat broad belly (y=15..29, x=3..28)
    belly_spans = {
        15: (5, 26),
        16: (4, 27),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (5, 26),
        27: (7, 24),
        28: (9, 22),
        29: (11, 20),
    }

    for y, (x1, x2) in belly_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                x == x1
                or x == x2
                or y == 29
                or (y == 15 and (x <= 5 or x >= 26))
                or (y > 15 and (x < belly_spans.get(y - 1, (x1, x2))[0] or x > belly_spans.get(y - 1, (x1, x2))[1]))
                or (y < 29 and (x < belly_spans.get(y + 1, (x1, x2))[0] or x > belly_spans.get(y + 1, (x1, x2))[1]))
            )
            if is_border:
                put(img, x, y, p_out)
                continue

            # Normalized lighting coordinates on squat 3/4 sphere-like belly
            # Top-left light source centered around (9.5, 18.0)
            dx = (x - 9.5) / 11.0
            dy = (y - 18.0) / 7.2
            dist = math.hypot(dx, dy)

            # 3/4 top shoulder plane (y=16..21) stays brighter than vertical/lower belly (y=22..28)
            if y <= 20:
                if dist < 0.35:
                    col = p_spc
                elif dist < 0.65:
                    col = p_hgl
                elif dist < 1.05:
                    col = p_brt
                elif dist < 1.40:
                    col = p_mid
                elif dist < 1.65:
                    col = p_drk
                else:
                    col = p_shd
            else:
                if dist < 0.58:
                    col = p_hgl
                elif dist < 0.95:
                    col = p_brt
                elif dist < 1.25:
                    col = p_mid
                elif dist < 1.52:
                    col = p_drk
                else:
                    col = p_shd

            # Subtle reflected cool rim light along bottom-right glaze curve
            if y >= 24 and x >= 17 and (x2 - x) in (1, 2) and y <= 27:
                col = p_bnc

            put(img, x, y, col)

    # Decorative 3/4 elliptical shoulder groove & highlight ridge across belly (accentuates 3/4 top plane)
    for x in range(5, 27):
        norm = (x - 15.5) / 11.5
        ry = int(round(20.2 + 1.8 * (1.0 - norm * norm)))
        if 4 < x < 27:
            if x <= 14:
                put(img, x, ry, p_drk if x > 11 else p_mid)
                put(img, x, ry - 1, p_hgl if x <= 11 else p_brt)
            elif x <= 20:
                put(img, x, ry, p_drk)
                put(img, x, ry - 1, p_mid)
            else:
                put(img, x, ry, p_shd)

    # Wet ceramic specular glint on top-left shoulder
    put(img, 8, 18, p_wet)
    put(img, 9, 18, p_wet)
    put(img, 7, 19, p_wet)
    put(img, 8, 19, p_spc)

    # Glaze foot ring detail at base (y=28)
    for x in range(10, 22):
        put(img, x, 28, p_mid if x <= 13 else (p_drk if x <= 17 else p_shd))

    # 3. Two hollow curved necks joining beneath central collar (y=5..16)
    # Outer spans for combined neck silhouette before punching teardrop hole
    neck_outer = {
        5: (10, 21),
        6: (10, 21),
        7: (10, 21),
        8: (8, 23),
        9: (7, 24),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (5, 26),
    }

    # Large teardrop opening coordinates (transparent pixels)
    teardrop_hole = {
        9: (15, 16),
        10: (15, 16),
        11: (14, 17),
        12: (13, 18),
        13: (13, 18),
        14: (13, 18),
        15: (13, 18),
        16: (14, 17),
    }

    # Draw left and right hollow necks + upper bridge
    for y, (x1, x2) in neck_outer.items():
        for x in range(x1, x2 + 1):
            if y in teardrop_hole and teardrop_hole[y][0] <= x <= teardrop_hole[y][1]:
                continue
            if x == x1 or x == x2:
                put(img, x, y, p_out)
                continue

            if y <= 7:
                # Joined collar beneath cork
                if x <= 13:
                    col = p_hgl if y == 6 else p_brt
                elif x <= 16:
                    col = p_brt if y == 6 else p_mid
                elif x <= 18:
                    col = p_drk
                else:
                    col = p_shd
            elif y == 8:
                # Arch splitting into two tubular necks
                if x in (8, 23):
                    col = p_out
                elif x <= 11:
                    col = p_hgl
                elif x <= 13:
                    col = p_brt
                elif x <= 17:
                    col = p_out  # top outline of teardrop opening
                elif x <= 20:
                    col = p_mid
                else:
                    col = p_shd
            else:
                # Left tubular neck vs Right tubular neck
                hx1, hx2 = teardrop_hole[y]
                if x < hx1:
                    # Left neck tube (x1..hx1-1)
                    if x == hx1 - 1:
                        col = p_out
                    else:
                        t = (x - (x1 + 1)) / max(1.0, (hx1 - 2) - (x1 + 1))
                        if t < 0.30:
                            col = p_hgl if y <= 13 else p_spc
                        elif t < 0.60:
                            col = p_brt
                        elif t < 0.85:
                            col = p_mid
                        else:
                            col = p_shd
                else:
                    # Right neck tube (hx2+1..x2)
                    if x == hx2 + 1:
                        col = p_out
                    else:
                        t = (x - (hx2 + 2)) / max(1.0, (x2 - 1) - (hx2 + 2))
                        # Top-left light catches the inner-left curve of the right tube
                        if t < 0.28:
                            col = p_brt if y >= 11 else p_mid
                        elif t < 0.55:
                            col = p_mid
                        elif t < 0.80:
                            col = p_drk
                        else:
                            col = p_shd
            put(img, x, y, col)

    # Specular glint on left hollow neck
    put(img, 8, 11, p_wet)
    put(img, 8, 12, p_spc)

    # Punch out the large teardrop opening & enforce clean 4-connected dark purple ceramic outline
    for y, (hx1, hx2) in teardrop_hole.items():
        put(img, hx1 - 1, y, p_out)
        put(img, hx2 + 1, y, p_out)
        for x in range(hx1, hx2 + 1):
            put(img, x, y, TRANSPARENT)
    # Close top and bottom saddle of teardrop opening
    hspan(img, 14, 17, 8, p_out)
    hspan(img, 14, 17, 17, p_out)
    # Highlight the 3/4 top belly saddle right in front of the teardrop opening
    hspan(img, 14, 16, 18, p_hgl)
    put(img, 17, 18, p_brt)

    # 4. 3/4 Glazed Collar Rim & Single Cork Stopper at Top (y=1..6)
    # Elliptical ceramic lip top plane visible around cork base (y=4..6, x=10..21)
    hspan(img, 11, 20, 4, p_out)
    put(img, 10, 5, p_out)
    put(img, 11, 5, p_spc)
    put(img, 12, 5, p_hgl)
    put(img, 19, 5, p_mid)
    put(img, 20, 5, p_drk)
    put(img, 21, 5, p_out)
    # Front lip ridge of joined ceramic collar at y=6
    put(img, 11, 6, p_hgl)
    put(img, 12, 6, p_spc)
    hspan(img, 13, 15, 6, p_hgl)
    hspan(img, 16, 18, 6, p_brt)
    put(img, 19, 6, p_mid)
    put(img, 20, 6, p_shd)

    # Single cork stopper plugged into the joined collar (y=1..5, x=12..19)
    # Cork top plane (3/4 oval at y=2..3) + short front face (y=4..5)
    hspan(img, 13, 18, 1, cork[0])
    put(img, 12, 2, cork[0])
    put(img, 13, 2, cork[6])
    put(img, 14, 2, cork[6])
    put(img, 15, 2, cork[5])
    put(img, 16, 2, cork[5])
    put(img, 17, 2, cork[4])
    put(img, 18, 2, cork[3])
    put(img, 19, 2, cork[0])

    put(img, 12, 3, cork[0])
    put(img, 13, 3, cork[5])
    put(img, 14, 3, cork[6])
    put(img, 15, 3, cork[5])
    put(img, 16, 3, cork[4])
    put(img, 17, 3, cork[4])
    put(img, 18, 3, cork[2])
    put(img, 19, 3, cork[0])

    put(img, 12, 4, cork[0])
    put(img, 13, 4, cork[4])
    put(img, 14, 4, cork[4])
    put(img, 15, 4, cork[3])
    put(img, 16, 4, cork[3])
    put(img, 17, 4, cork[2])
    put(img, 18, 4, cork[1])
    put(img, 19, 4, cork[0])

    # Cork seated seam at y=5 inside ceramic mouth
    put(img, 13, 5, cork[1])
    put(img, 14, 5, cork[3])
    put(img, 15, 5, cork[2])
    put(img, 16, 5, cork[2])
    put(img, 17, 5, cork[1])
    put(img, 18, 5, cork[0])

    return img


def paint_pear(
    img: Image.Image,
    x_left: int,
    y_top: int,
    row_spans: list[tuple[int, int]],
    stem_x: int,
) -> None:
    """Draws one large upright yellow pear with 3/4 top stem dimple and woody stem."""
    yel = PAL["yellow"]
    wd = PAL["wood"]
    moss = PAL["moss"]
    org = PAL["orange"]

    h = len(row_spans)
    max_w = max(rx2 - rx1 + 1 for rx1, rx2 in row_spans)

    for dy, (rx1, rx2) in enumerate(row_spans):
        y = y_top + dy
        for dx in range(rx1, rx2 + 1):
            x = x_left + dx
            prev_span = row_spans[dy - 1] if dy > 0 else (99, -99)
            next_span = row_spans[dy + 1] if dy < h - 1 else (99, -99)
            is_outline = (
                dy == 0
                or dy == h - 1
                or dx == rx1
                or dx == rx2
                or dx < prev_span[0]
                or dx > prev_span[1]
                or dx < next_span[0]
                or dx > next_span[1]
            )
            if is_outline:
                put(img, x, y, yel[0])
                continue

            # Top-left spherical pear shading across neck and plump belly
            lx = (dx - max_w * 0.33) / (max_w * 0.48)
            ly = (dy - h * 0.42) / (h * 0.48)
            d = math.hypot(lx, ly)

            if d < 0.36:
                col = yel[5]
            elif d < 0.72:
                col = yel[4]
            elif d < 1.04:
                col = yel[3]
            elif d < 1.32:
                col = yel[2]
            else:
                col = yel[1]

            # Subtle warm ripe blush pixel on mid-belly
            if 0.72 <= d < 0.88 and dy == int(h * 0.62) and dx == int(max_w * 0.42):
                col = org[4]

            put(img, x, y, col)

    # 3/4 stem dimple on upper crown plane (dy=1..2)
    sx = x_left + stem_x
    put(img, sx - 1, y_top + 2, moss[3])
    put(img, sx, y_top + 2, yel[2])
    put(img, sx + 1, y_top + 2, yel[1])
    put(img, sx - 2, y_top + 2, yel[5])

    # Upright curved woody stem emerging from crown dimple
    put(img, sx, y_top + 1, wd[0])
    put(img, sx + 1, y_top + 1, wd[2])
    put(img, sx, y_top, wd[0])
    put(img, sx + 1, y_top, wd[3])
    put(img, sx, y_top - 1, wd[0])
    put(img, sx + 1, y_top - 1, wd[4])
    put(img, sx + 1, y_top - 2, wd[0])
    put(img, sx + 2, y_top - 2, wd[5])


def draw_pear_bin() -> Image.Image:
    """
    fa-market-pear-bin: 32x32 px.
    Three large yellow pears sit stem-up in a low triangular pine crate,
    with the nearest pear bulging through a wide notch in the front board.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    pine = PAL["cedar"]
    wd = PAL["wood"]
    straw = PAL["straw"]
    shd_outer = PAL["pavement"][0]
    shd_inner = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under triangular crate and bulging front pear
    hspan(img, 2, 29, 27, shd_outer)
    hspan(img, 3, 28, 28, shd_inner)
    hspan(img, 10, 21, 29, shd_outer)
    hspan(img, 12, 19, 29, shd_inner)

    # 2. Low triangular pine crate back apex, two diagonal side boards, and dark interior (y=2..19)
    for y in range(2, 20):
        t = (y - 2) / 17.0
        lx = int(round(14.5 - t * 13.5))  # 15 at y=2 -> 1 at y=19
        rx = 31 - lx                      # 16 at y=2 -> 30 at y=19

        for x in range(lx, rx + 1):
            if y == 2 or x == lx or x == rx:
                put(img, x, y, pine[0])
            elif y == 3 and lx < x < rx:
                put(img, x, y, pine[6] if x <= 15 else pine[5])
            elif y == 4 and lx < x < rx:
                if x in (15, 16):
                    put(img, x, y, pine[2])
                else:
                    put(img, x, y, pine[6] if x < 15 else pine[5])
            elif x <= lx + 2:
                # 3/4 top thickness of back-left pine board (bright top-left lighting)
                put(img, x, y, pine[6] if x == lx + 1 else pine[5])
            elif x == lx + 3:
                put(img, x, y, pine[2])
            elif x >= rx - 2:
                # 3/4 top thickness of back-right pine board
                put(img, x, y, pine[4] if x == rx - 1 else pine[5])
            elif x == rx - 3:
                put(img, x, y, pine[1])
            else:
                # Interior vertical wall faces near back apex & dark crate floor with wood shavings
                dist_from_apex = y - max(5, int(round(2 + abs(x - 15.5) * 17.0 / 13.5)) + 3)
                if dist_from_apex < 4:
                    if x in (15, 16):
                        put(img, x, y, pine[0])
                    elif x < 15:
                        put(img, x, y, pine[1] if dist_from_apex >= 2 else wd[2])
                    else:
                        put(img, x, y, pine[3] if dist_from_apex < 2 else pine[2])
                else:
                    if (x + y * 3) % 7 == 0:
                        put(img, x, y, straw[2])
                    elif (x * 2 + y) % 5 == 0:
                        put(img, x, y, straw[1])
                    else:
                        put(img, x, y, wd[1])

    # 3. Back-left and back-right large yellow pears sitting stem-up inside crate
    back_pear_shape = [
        (3, 6),  # dy=0
        (2, 7),  # dy=1
        (2, 7),  # dy=2
        (2, 7),  # dy=3
        (1, 8),  # dy=4
        (0, 9),  # dy=5
        (0, 9),  # dy=6
        (0, 9),  # dy=7
        (0, 9),  # dy=8
        (1, 8),  # dy=9
        (2, 7),  # dy=10
    ]
    paint_pear(img, x_left=5, y_top=9, row_spans=back_pear_shape, stem_x=4)
    paint_pear(img, x_left=17, y_top=9, row_spans=back_pear_shape, stem_x=4)

    # 4. Front pine board (x=1..30, y=19..27) with a wide central notch (x=10..21)
    for y in range(19, 28):
        for x in range(1, 31):
            in_notch_cutout = (
                (y == 19 and 10 <= x <= 21)
                or (y == 20 and 10 <= x <= 21)
                or (y == 21 and 10 <= x <= 21)
                or (y == 22 and 11 <= x <= 20)
                or (y == 23 and 11 <= x <= 20)
                or (y == 24 and 11 <= x <= 20)
            )
            if in_notch_cutout:
                continue

            # Outer board boundaries & notch step outlines
            if x in (1, 30) or y == 27:
                put(img, x, y, pine[0])
            elif y == 19:
                # Inner top edge of front pine board
                put(img, x, y, pine[2] if x < 10 else pine[1])
            elif y == 20:
                # 3/4 top plane of front board wings
                if x == 9 or x == 22:
                    put(img, x, y, pine[2])
                elif x < 10:
                    put(img, x, y, pine[6] if x <= 6 else pine[5])
                else:
                    put(img, x, y, pine[5] if x <= 25 else pine[4])
            elif y == 21:
                # Front upper bevel line
                if x in (9, 22):
                    put(img, x, y, pine[0])
                else:
                    put(img, x, y, pine[2] if x < 10 else pine[1])
            elif 22 <= y <= 24 and x in (10, 21):
                # Sloped/stepped inner walls of the wide notch
                # Right notch inner cut (x=21) faces top-left light; left cut (x=10) is in shadow
                put(img, x, y, pine[0] if x == 10 else pine[5])
            elif y == 25 and 10 <= x <= 21:
                # Low sill top beneath notch
                put(img, x, y, pine[1])
            else:
                # Front face of pine crate board with wood grain, plank seam (y=24), and corner nails
                if y == 24 and (x < 9 or x > 22):
                    col = pine[2] if x < 16 else pine[1]
                elif x in (3, 28) and y in (22, 25):
                    col = pine[1]  # nail heads
                elif x < 10:
                    col = pine[5] if (x + y) % 4 == 0 else pine[4]
                elif x > 21:
                    col = pine[3] if x <= 26 else pine[2]
                    if (x + y) % 5 == 0 and x <= 27:
                        col = pine[4]
                else:
                    # Low sill front strip at y=26 under bulging pear
                    col = pine[1] if 12 <= x <= 19 else pine[2]
                put(img, x, y, col)

    # Reinforce notch outline edges
    for y in range(22, 25):
        put(img, 9, y, pine[3])
        put(img, 22, y, pine[1])

    # 5. Nearest large yellow pear bulging forward through the wide notch in the front board
    front_pear_shape = [
        (4, 7),   # dy=0  (y=13)
        (3, 8),   # dy=1  (y=14)
        (3, 8),   # dy=2  (y=15)
        (2, 9),   # dy=3  (y=16)
        (1, 10),  # dy=4  (y=17)
        (0, 11),  # dy=5  (y=18)
        (0, 11),  # dy=6  (y=19)
        (0, 11),  # dy=7  (y=20 - crosses front board plane)
        (0, 11),  # dy=8  (y=21 - bulges through wide notch)
        (0, 11),  # dy=9  (y=22)
        (1, 10),  # dy=10 (y=23)
        (1, 10),  # dy=11 (y=24)
        (2, 9),   # dy=12 (y=25)
        (4, 7),   # dy=13 (y=26 - rounded bottom resting over low sill)
    ]
    paint_pear(img, x_left=10, y_top=13, row_spans=front_pear_shape, stem_x=5)

    return img


def paint_gingerbread_heart(img: Image.Image, cx: int, top_y: int) -> None:
    """
    Draws an 11px-wide upright heart-shaped gingerbread cookie in 3/4 view:
    visible top cookie thickness + rich spiced brown crumb + 2px thick cream icing border.
    Legend:
      '.' = transparent, 'O' = dark cookie outline, 'L' = warm lit top-left outline,
      'T' = 3/4 cookie top-edge thickness, 'I' = thick cream icing border, 'G' = gingerbread center.
    """
    gb = PAL["floorwood"]
    ic = PAL["cream"]
    cha = PAL["cha"]

    template = [
        "..LLL.OOO..",  # dy=0: lobe top outlines with center cleft
        ".LTTTLTTTO.",  # dy=1: 3/4 top baked cookie thickness plane
        "LIIIIOIIIIO",  # dy=2: top arc of thick cream icing border
        "LIIGIIIGIIO",  # dy=3: 2px thick icing outer + inner cleft dip
        "OIIGGIGGIIO",  # dy=4: 2px thick icing + heart-shaped gingerbread center
        "OIIGGGGGIIO",  # dy=5
        "OIIGGGGGIIO",  # dy=6
        ".OIIGGGIIO.",  # dy=7
        ".OIIGGGIIO.",  # dy=8
        "..OIIGIIO..",  # dy=9
        "..OIIIIIO..",  # dy=10: thick cream icing V-border join above rim
        "...OIIIO...",  # dy=11: bottom point of thick cream icing border
        "...OGGGO...",  # dy=12: lower cookie base tucking behind basket rim
        "....OGO....",  # dy=13
        ".....O.....",  # dy=14
    ]

    for dy, row in enumerate(template):
        y = top_y + dy
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            dx = i - 5
            x = cx + dx
            if ch == "O":
                col = gb[0]
            elif ch == "L":
                col = gb[1]
            elif ch == "T":
                col = gb[5] if dx < 0 else gb[4]
            elif ch == "I":
                # 3D piped volume on the 2px-thick cream icing border
                if dy <= 3 and dx <= 1:
                    col = ic[6]
                elif dx < -1 or (dy <= 5 and dx <= 2):
                    col = ic[5]
                elif dx <= 2 and dy <= 9:
                    col = ic[4]
                else:
                    col = ic[3]
            else:  # 'G' spiced gingerbread interior
                if dx <= -1 and dy <= 6:
                    col = gb[4]
                elif (dx + dy) % 4 == 0:
                    col = cha[5]
                elif dx >= 1 or dy >= 8:
                    col = gb[2]
                else:
                    col = gb[3]
            put(img, x, y, col)


def draw_gingerbread_hearts() -> Image.Image:
    """
    fa-market-gingerbread-hearts: 32x32 px.
    Three palm-sized heart-shaped gingerbreads stand upright in a low oval basket,
    each with a thick cream icing border visible above the front rim.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    st = PAL["straw"]
    wd = PAL["wood"]
    shd_outer = PAL["pavement"][0]
    shd_inner = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under oval basket
    hspan(img, 4, 26, 27, shd_outer)
    hspan(img, 3, 27, 28, shd_outer)
    hspan(img, 6, 24, 28, shd_inner)
    hspan(img, 7, 23, 29, shd_outer)

    # 2. Back half of oval basket opening & dark interior cavity (cx=15, x=1..29, y=10..20)
    for x in range(1, 30):
        u = (x - 15.0) / 14.0
        arc = math.sqrt(max(0.0, 1.0 - u * u))
        y_back = int(round(15.5 - 5.2 * arc))
        y_front = int(round(15.5 + 4.2 * arc))

        # Back braided rim (2px thick)
        put(img, x, y_back, st[0])
        if x not in (1, 29):
            rim_col = st[4] if x < 12 else (st[3] if x < 21 else st[2])
            if x % 3 == 0:
                rim_col = st[2] if x < 16 else st[1]
            put(img, x, y_back + 1, rim_col)
            put(img, x, y_back + 2, st[1])

        # Shaded basket interior behind cookies
        for y in range(y_back + 3, y_front + 2):
            put(img, x, y, wd[0] if y > y_back + 4 else wd[1])

    # 3. Three upright palm-sized gingerbread hearts (left & right slightly back, center slightly forward)
    # Left heart (cx=6, top_y=4): icing border spans y=6..15, front rim at x=6 is y=18
    paint_gingerbread_heart(img, cx=6, top_y=4)
    # Right heart (cx=24, top_y=4): icing border spans y=6..15, front rim at x=24 is y=18
    paint_gingerbread_heart(img, cx=24, top_y=4)
    # Center heart (cx=15, top_y=6): icing border spans y=8..17, front rim at x=15 is y=20
    paint_gingerbread_heart(img, cx=15, top_y=6)

    # 4. Low oval basket front braided rim & woven wicker front wall drawn over cookie bases
    # First draw woven lower basket wall (y_rim+2 down to oval bottom y_bot)
    for y in range(16, 28):
        # Basket tapers inward toward the bottom
        t_bot = max(0.0, (y - 16.0) / 11.0)
        half_w = int(round(14.0 - 7.5 * (t_bot ** 1.45)))
        x1, x2 = 15 - half_w, 15 + half_w

        for x in range(x1, x2 + 1):
            u = (x - 15.0) / 14.0
            arc = math.sqrt(max(0.0, 1.0 - u * u))
            y_rim = int(round(15.5 + 4.2 * arc))
            if y < y_rim + 2:
                continue

            next_t = max(0.0, (y + 1 - 16.0) / 11.0)
            next_hw = int(round(14.0 - 7.5 * (next_t ** 1.45)))
            is_bottom_or_side = (
                y == 27
                or x == x1
                or x == x2
                or x < 15 - next_hw
                or x > 15 + next_hw
            )
            if is_bottom_or_side:
                put(img, x, y, st[0])
                continue

            # Basketweave horizontal & vertical wicker pattern shaded left-to-right and top-to-bottom
            cell = ((x + (y % 2) * 2) // 2 + y) % 2
            if x < 9:
                col = st[4] if cell == 0 else st[3]
            elif x < 18:
                col = st[3] if cell == 0 else st[2]
            elif x < 24:
                col = st[2] if cell == 0 else st[1]
            else:
                col = st[1]

            # Shadow directly beneath rolled rim overhang and along bottom edge
            if y == y_rim + 2:
                col = st[1] if x < 18 else st[0]
            elif y >= 26:
                col = st[1]

            put(img, x, y, col)

    # Finally draw the continuous braided front rim of the oval basket on top
    for x in range(1, 30):
        u = (x - 15.0) / 14.0
        arc = math.sqrt(max(0.0, 1.0 - u * u))
        y_rim = int(round(15.5 + 4.2 * arc))

        if x in (1, 29):
            put(img, x, y_rim - 1, st[0])
            put(img, x, y_rim, st[3] if x == 1 else st[1])
            put(img, x, y_rim + 1, st[0])
            continue

        # Upper dark outline separating rim from gingerbread bases
        put(img, x, y_rim, st[0])

        # Braided diagonal twist along 2px thick front rim (y_rim+1 and y_rim+2)
        twist = (x % 3 == 0)
        if x < 10:
            c_top = st[3] if twist else st[5]
            c_bot = st[2] if twist else st[4]
        elif x < 20:
            c_top = st[2] if twist else st[4]
            c_bot = st[1] if twist else st[3]
        else:
            c_top = st[1] if twist else st[3]
            c_bot = st[1] if twist else st[2]

        put(img, x, y_rim + 1, c_top)
        put(img, x, y_rim + 2, c_bot)

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-twist-jug": draw_twist_jug(),
        "fa-market-pear-bin": draw_pear_bin(),
        "fa-market-gingerbread-hearts": draw_gingerbread_hearts(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()