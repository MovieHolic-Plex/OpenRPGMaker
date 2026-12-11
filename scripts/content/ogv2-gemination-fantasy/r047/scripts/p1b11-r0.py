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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-gingham-jam-jar-sled (48x32)
# ---------------------------------------------------------------------------
def _draw_jam_jar(img: Image.Image, cx: int, bow_offset: int, check_phase: int) -> None:
    # Flaring ruffled gingham skirt bottom edge profile for dx in -8..8
    hem_offsets = {
        -8: 9, -7: 10, -6: 11, -5: 10, -4: 11, -3: 12, -2: 12, -1: 11,
        0: 12, 1: 12, 2: 11, 3: 12, 4: 11, 5: 10, 6: 11, 7: 10, 8: 9,
    }

    # 1) Broad crimson jam jar body (width 15 px: dx = -7..+7, y = 9..21)
    for dx in range(-7, 8):
        adx = abs(dx)
        if adx <= 4:
            y_bot = 21
        elif adx <= 6:
            y_bot = 20
        else:
            y_bot = 19

        y_top_jar = 9 if adx <= 6 else 10
        x = cx + dx

        for y in range(y_top_jar, y_bot + 1):
            is_left_edge = (dx == -7) or (dx == -6 and y == 20) or (dx == -4 and y == 21)
            is_right_edge = (dx == 7) or (dx == 6 and y == 20) or (dx == 4 and y == 21)
            is_bottom_edge = (y == y_bot)

            if is_left_edge or is_right_edge or is_bottom_edge:
                outline = PAL["red"][0] if dx < 0 else PAL["maple"][0]
                pset(img, x, y, outline)
                continue

            # Cylindrical crimson jam + thick glass shading
            if dx == -6:
                col = PAL["red"][2]
            elif dx in (-5, -4):
                col = PAL["red"][4] if y <= 15 else PAL["red"][3]
            elif dx in (-3, -2):
                col = PAL["red"][3] if y <= 16 else PAL["red"][2]
            elif dx in (-1, 0):
                col = PAL["red"][2] if y <= 14 else PAL["maple"][2]
            elif dx in (1, 2):
                col = PAL["maple"][2] if y <= 15 else PAL["red"][1]
            elif dx in (3, 4, 5):
                col = PAL["maple"][1]
            else:
                # Subtle thick-glass bounce light along right interior edge
                col = PAL["pink"][2] if 13 <= y <= 18 else PAL["maple"][1]

            # Refractive glass base rim highlight
            if y == y_bot - 1 and -4 <= dx <= 3:
                col = PAL["pink"][3] if dx <= -1 else PAL["pink"][2]

            # Under-skirt cast shadow around jar shoulder
            hem_y = hem_offsets.get(dx, 11)
            if y == hem_y + 1:
                col = PAL["maple"][0] if dx >= 1 else PAL["red"][1]

            pset(img, x, y, col)

    # Berry jam depth flecks
    for fdx, fy, fcol in [
        (-2, 15, PAL["maple"][1]),
        (0, 18, PAL["maple"][1]),
        (2, 14, PAL["red"][2]),
        (-3, 18, PAL["red"][4]),
    ]:
        pset(img, cx + fdx, fy, fcol)

    # Crisp curved glass window specular highlights on top-left
    for hy in range(13, 17):
        pset(img, cx - 5, hy, PAL["white"][6] if hy <= 15 else PAL["pink"][5])
    pset(img, cx - 4, 13, PAL["pink"][5])
    pset(img, cx - 4, 14, PAL["pink"][4])
    pset(img, cx - 5, 18, PAL["pink"][5])

    # 2) Gingham cloth cap: flaring skirt (y = 6..12) + 3/4 top lid plane (y = 1..6)
    def gingham_shade(x_pos: int, y_pos: int, light_zone: int) -> tuple[int, int, int, int]:
        gx = ((x_pos + check_phase) // 2) % 2
        gy = ((y_pos + check_phase) // 2) % 2
        if gx == 0 and gy == 0:
            # White check
            if light_zone >= 1:
                return PAL["white"][6]
            if light_zone == 0:
                return PAL["white"][4]
            return PAL["white"][2]
        if gx != gy:
            # Mid gingham pink-red check
            if light_zone >= 1:
                return PAL["pink"][4]
            if light_zone == 0:
                return PAL["pink"][3]
            return PAL["pink"][2]
        # Deep crimson gingham intersection check
        if light_zone >= 1:
            return PAL["red"][3]
        if light_zone == 0:
            return PAL["red"][2]
        return PAL["red"][1]

    # Flaring pleated gingham skirt over shoulders
    for dx in range(-8, 9):
        adx = abs(dx)
        x = cx + dx
        y_end = hem_offsets[dx]
        if adx <= 5:
            y_start = 6
        elif adx == 6:
            y_start = 7
        elif adx == 7:
            y_start = 8
        else:
            y_start = 9

        for y in range(y_start, y_end + 1):
            is_outer = (adx == 8) or (adx == 7 and y == 8) or (adx == 6 and y == 7)
            if y == y_end or is_outer:
                outline = PAL["pink"][0] if dx < 0 else PAL["red"][0]
                pset(img, x, y, outline)
            else:
                if dx <= -3:
                    lzone = 1
                elif dx <= 2:
                    lzone = 0
                else:
                    lzone = -1
                col = gingham_shade(x, y, lzone)
                # Subtle radial cloth fold creases
                if dx in (-3, 2) and y >= y_end - 2:
                    col = PAL["pink"][2] if dx < 0 else PAL["red"][1]
                pset(img, x, y, col)

    # 3/4 elliptical top lid surface of the gingham cloth cap (y = 1..6, rx = 5.6, ry = 2.6)
    for y in range(1, 7):
        for dx in range(-6, 7):
            nx = dx / 5.7
            ny = (y - 3.8) / 2.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                x = cx + dx
                # Check if boundary pixel of top dome (upper arc)
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1)):
                    nnx = (dx + ox) / 5.7
                    nny = (y + oy - 3.8) / 2.6
                    if nnx * nnx + nny * nny > 1.0:
                        is_edge = True
                        break
                if is_edge and y <= 5:
                    pset(img, x, y, PAL["pink"][0] if dx <= 0 else PAL["red"][0])
                else:
                    if dx <= -1 and y <= 4:
                        lzone = 1
                    elif dx <= 3:
                        lzone = 0
                    else:
                        lzone = -1
                    pset(img, x, y, gingham_shade(x, y, lzone))

    # 3) Hemp twine tie wrapping the neck + front bow knot
    for dx in range(-5, 6):
        x = cx + dx
        ty = 6 if abs(dx) >= 4 else 7
        if abs(dx) == 5:
            tcol = PAL["straw"][1]
        elif dx <= -1:
            tcol = PAL["straw"][5]
        elif dx <= 2:
            tcol = PAL["straw"][4]
        else:
            tcol = PAL["straw"][2]
        pset(img, x, ty, tcol)

    bx = cx + bow_offset
    pset(img, bx, 7, PAL["straw"][5])
    pset(img, bx - 1, 8, PAL["straw"][4])
    pset(img, bx + 1, 8, PAL["straw"][3])
    pset(img, bx - 1, 9, PAL["straw"][2])
    pset(img, bx + 1, 9, PAL["straw"][1])


def draw_gingham_jam_jar_sled() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1) Ground contact shadow (leaves y=25..28 transparent daylight gap under central sled deck)
    draw.rectangle([5, 29, 42, 30], fill=PAL["asphalt"][0])
    hline(img, 5, 14, 30, PAL["ink"][0])
    hline(img, 33, 42, 30, PAL["ink"][0])
    hline(img, 7, 13, 29, PAL["ink"][0])
    hline(img, 34, 40, 29, PAL["ink"][0])
    pset(img, 4, 29, PAL["asphalt"][1])
    pset(img, 43, 29, PAL["asphalt"][1])

    # 2) Rear runner glides & vertical oak stanchions underneath the sled deck
    for base_x, is_left in ((9, True), (35, False)):
        # Vertical stanchion block under deck (y = 24..28)
        for y in range(24, 29):
            pset(img, base_x, y, PAL["wood"][0])
            pset(img, base_x + 1, y, PAL["wood"][3] if is_left else PAL["wood"][2])
            pset(img, base_x + 2, y, PAL["wood"][2] if is_left else PAL["wood"][1])
            pset(img, base_x + 3, y, PAL["wood"][0])

    # Outer receding runner tails peeking under left/right back corners of deck
    for rx, ry, rcol in [
        (5, 24, PAL["wood"][0]), (6, 25, PAL["wood"][0]),
        (6, 24, PAL["wood"][3]), (7, 25, PAL["wood"][3]),
        (7, 26, PAL["wood"][0]), (8, 26, PAL["wood"][2]),
        (42, 24, PAL["wood"][0]), (41, 25, PAL["wood"][0]),
        (41, 24, PAL["wood"][2]), (40, 25, PAL["wood"][2]),
        (40, 26, PAL["wood"][0]), (39, 26, PAL["wood"][1]),
    ]:
        pset(img, rx, ry, rcol)

    # 3) Short slatted oak sled deck in 3/4 perspective (y = 14..24)
    for y in range(14, 25):
        if y == 14:
            x0, x1 = 6, 41
        elif y <= 16:
            x0, x1 = 5, 42
        elif y <= 19:
            x0, x1 = 4, 43
        elif y <= 23:
            x0, x1 = 3, 44
        else:
            x0, x1 = 4, 43

        for x in range(x0, x1 + 1):
            if y in (14, 24) or x in (x0, x1):
                pset(img, x, y, PAL["wood"][0])
            elif y in (17, 20):
                # Horizontal plank seams between the 3 oak slats
                pset(img, x, y, PAL["wood"][1] if x % 7 != 0 else PAL["wood"][2])
            elif y == 22:
                # Sunlit front-top bevel edge of the oak deck
                if x < 18:
                    pset(img, x, y, PAL["cedar"][5])
                elif x < 34:
                    pset(img, x, y, PAL["wood"][6])
                else:
                    pset(img, x, y, PAL["wood"][5])
            elif y == 23:
                # Front vertical apron thickness of oak deck
                if x in (10, 37):
                    pset(img, x, y, PAL["steel"][4])
                elif x < 20:
                    pset(img, x, y, PAL["wood"][4])
                elif x < 35:
                    pset(img, x, y, PAL["wood"][3])
                else:
                    pset(img, x, y, PAL["wood"][2])
            else:
                # Top surface of oak slats with wood grain
                grain = ((x * 3 + y * 5) % 7)
                if x < 18:
                    col = PAL["wood"][6] if grain == 0 else (PAL["wood"][5] if grain < 5 else PAL["wood"][4])
                elif x < 33:
                    col = PAL["wood"][5] if grain < 3 else PAL["wood"][4]
                else:
                    col = PAL["wood"][4] if grain < 2 else PAL["wood"][3]
                pset(img, x, y, col)

    # Soft cast shadows from the two jars onto the oak deck
    for jcx in (15, 32):
        for y in range(19, 23):
            for x in range(jcx - 6, jcx + 9):
                if 4 <= x <= 43 and y not in (20,):
                    pset(img, x, y, PAL["wood"][1] if y < 22 else PAL["wood"][3])

    # 4) Two broad crimson jam jars with gingham cloth caps
    _draw_jam_jar(img, cx=15, bow_offset=-1, check_phase=0)
    _draw_jam_jar(img, cx=32, bow_offset=1, check_phase=1)

    # 5) Curved front sled runners curling up into gooseneck scrolls in front of the deck
    w0, w2, w3, w4, w5, w6 = (
        PAL["wood"][0], PAL["wood"][2], PAL["wood"][3],
        PAL["wood"][4], PAL["wood"][5], PAL["wood"][6],
    )
    c5, c6 = PAL["cedar"][5], PAL["cedar"][6]
    s0, s2, s3, s4, s5 = (
        PAL["steel"][0], PAL["steel"][2], PAL["steel"][3],
        PAL["steel"][4], PAL["steel"][5],
    )

    # Left curved runner & scroll (x = 3..12, y = 19..29)
    left_runner_pixels = [
        # Bottom steel-shod glide & lower sweep
        (7, 29, s0), (8, 29, s4), (9, 29, s4), (10, 29, s3), (11, 29, s2), (12, 29, s0),
        (5, 28, s0), (6, 28, s5), (7, 28, w5), (8, 28, w4), (9, 28, w3), (10, 28, w2), (11, 28, w0),
        (4, 27, w0), (5, 27, s5), (6, 27, c5), (7, 27, w5), (8, 27, w3), (9, 27, w0),
        (3, 26, w0), (4, 26, s5), (5, 26, c5), (6, 26, w4), (7, 26, w0),
        (3, 25, w0), (4, 25, c6), (5, 25, w5), (6, 25, w0),
        (3, 24, w0), (4, 24, c6), (5, 24, w5), (6, 24, w0),
        (3, 23, w0), (4, 23, c6), (5, 23, w5), (6, 23, w0),
        # Upper gooseneck C-scroll arch curling back inward (open hole at x=6..7, y=22..23)
        (3, 22, w0), (4, 22, c6), (5, 22, c5), (6, 22, w0), (8, 22, w0), (9, 22, w4), (10, 22, w0),
        (4, 21, w0), (5, 21, c6), (6, 21, c5), (7, 21, w6), (8, 21, w5), (9, 21, w3), (10, 21, w0),
        (5, 20, w0), (6, 20, w0), (7, 20, w0), (8, 20, w0), (9, 20, w0),
        (8, 23, w0), (9, 23, w0),
    ]
    for rx, ry, rcol in left_runner_pixels:
        pset(img, rx, ry, rcol)

    # Right curved runner & scroll (x = 35..44, y = 19..29), shaded for top-left light
    right_runner_pixels = [
        (35, 29, s0), (36, 29, s4), (37, 29, s3), (38, 29, s3), (39, 29, s2), (40, 29, s0),
        (36, 28, w0), (37, 28, w3), (38, 28, w3), (39, 28, w4), (40, 28, w3), (41, 28, s3), (42, 28, s0),
        (38, 27, w0), (39, 27, w4), (40, 27, w5), (41, 27, w3), (42, 27, s3), (43, 27, w0),
        (40, 26, w0), (41, 26, w5), (42, 26, w4), (43, 26, s3), (44, 26, w0),
        (41, 25, w0), (42, 25, c5), (43, 25, w3), (44, 25, w0),
        (41, 24, w0), (42, 24, c5), (43, 24, w3), (44, 24, w0),
        (41, 23, w0), (42, 23, c5), (43, 23, w3), (44, 23, w0),
        # Upper gooseneck C-scroll arch curling back inward (open hole at x=40..41, y=22..23)
        (37, 22, w0), (38, 22, w4), (39, 22, w0), (41, 22, w0), (42, 22, c5), (43, 22, w3), (44, 22, w0),
        (37, 21, w0), (38, 21, c5), (39, 21, w6), (40, 21, w5), (41, 21, w5), (42, 21, w3), (43, 21, w0),
        (38, 20, w0), (39, 20, w0), (40, 20, w0), (41, 20, w0), (42, 20, w0),
        (38, 23, w0), (39, 23, w0),
    ]
    for rx, ry, rcol in right_runner_pixels:
        pset(img, rx, ry, rcol)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-bamboo-flute-bundle-bin (32x48)
# ---------------------------------------------------------------------------
def _draw_bamboo_flute(
    img: Image.Image,
    x_top: float,
    y_top: int,
    x_bot: float,
    y_bot: int,
    nodes_y: list[int],
    bind_y: int,
    holes_y: list[int],
    variant: str,
) -> None:
    if variant == "olive":
        out_c = PAL["moss"][0]
        shades = [
            PAL["moss"][0],
            PAL["moss"][4],
            PAL["straw"][5],
            PAL["moss"][4],
            PAL["moss"][3],
            PAL["moss"][2],
            PAL["moss"][0],
        ]
        node_hi = PAL["straw"][5]
        node_crease = PAL["moss"][1]
        rim_mid = PAL["moss"][3]
    elif variant == "amber":
        out_c = PAL["straw"][0]
        shades = [
            PAL["straw"][0],
            PAL["cedar"][5],
            PAL["cedar"][6],
            PAL["straw"][4],
            PAL["cedar"][4],
            PAL["straw"][1],
            PAL["straw"][0],
        ]
        node_hi = PAL["cream"][5]
        node_crease = PAL["cedar"][2]
        rim_mid = PAL["cedar"][4]
    else:
        out_c = PAL["straw"][0]
        shades = [
            PAL["straw"][0],
            PAL["straw"][4],
            PAL["straw"][5],
            PAL["straw"][4],
            PAL["straw"][3],
            PAL["straw"][1],
            PAL["straw"][0],
        ]
        node_hi = PAL["cream"][5]
        node_crease = PAL["straw"][1]
        rim_mid = PAL["straw"][3]

    span = max(1, y_bot - y_top)

    # 1) Cylindrical bamboo shaft from y_top + 3 down to y_bot
    for y in range(y_top + 3, y_bot + 1):
        t = (y - y_top) / span
        cx = int(round(x_top + t * (x_bot - x_top)))

        for idx, dx in enumerate(range(-3, 4)):
            col = shades[idx]
            if y == bind_y and -2 <= dx <= 2:
                # Decorative crimson thread binding
                bind_ramp = [PAL["red"][2], PAL["red"][4], PAL["red"][3], PAL["red"][2], PAL["red"][1]]
                col = bind_ramp[dx + 2]
            elif y in nodes_y and -2 <= dx <= 2:
                col = node_hi if dx <= 0 else shades[3]
            elif (y - 1) in nodes_y and -2 <= dx <= 2:
                col = node_crease if dx >= 0 else shades[4]
            pset(img, cx + dx, y, col)

        # Subtle 1px bamboo joint bump at upper node
        if y == nodes_y[0]:
            if variant != "amber":
                pset(img, cx - 4, y, out_c)
                pset(img, cx - 3, y, node_hi)
            if variant != "olive":
                pset(img, cx + 4, y, out_c)
                pset(img, cx + 3, y, shades[4])

    # 2) 3/4 elliptical open top showing bamboo wall thickness and dark hollow bore
    cx_t = int(round(x_top))
    for dx in range(-2, 3):
        pset(img, cx_t + dx, y_top, out_c)

    for dy in (1, 2):
        y = y_top + dy
        pset(img, cx_t - 3, y, out_c)
        pset(img, cx_t - 2, y, node_hi)
        pset(img, cx_t - 1, y, PAL["darkwood"][0])
        pset(img, cx_t, y, PAL["darkwood"][0])
        pset(img, cx_t + 1, y, PAL["darkwood"][0])
        pset(img, cx_t + 2, y, rim_mid)
        pset(img, cx_t + 3, y, out_c)

    # Front rim lip of the open bamboo top with subtle embouchure blowing notch
    y_lip = y_top + 3
    pset(img, cx_t - 3, y_lip, out_c)
    pset(img, cx_t - 2, y_lip, node_hi)
    pset(img, cx_t - 1, y_lip, PAL["straw"][5])
    pset(img, cx_t, y_lip, PAL["straw"][2])  # Uta-guchi / blowing notch
    pset(img, cx_t + 1, y_lip, PAL["straw"][4])
    pset(img, cx_t + 2, y_lip, rim_mid)
    pset(img, cx_t + 3, y_lip, out_c)

    # 3) Bold dark finger holes facing forward with bottom wall-thickness glint
    for hy in holes_y:
        t = (hy - y_top) / span
        hcx = int(round(x_top + t * (x_bot - x_top)))
        for dy in (0, 1):
            pset(img, hcx - 1, hy + dy, PAL["darkwood"][0])
            pset(img, hcx, hy + dy, PAL["darkwood"][0])
        pset(img, hcx - 1, hy + 2, node_hi)
        pset(img, hcx, hy + 2, shades[3])


def draw_bamboo_flute_bundle_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1) Soft opaque ground contact shadow under the crock
    for y in range(43, 47):
        for x in range(4, 28):
            nx = (x - 15.8) / 11.2
            ny = (y - 44.6) / 2.1
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                pset(img, x, y, PAL["ink"][0] if d2 < 0.65 else PAL["asphalt"][1])

    # 2) Low red stoneware crock body (y = 29..45, x = 3..28)
    def crock_rx(y_val: int) -> float:
        if y_val <= 32:
            return 10.6
        if y_val <= 38:
            return 11.5
        if y_val <= 41:
            return 11.5 - (y_val - 38) * 0.45
        return 10.1

    for y in range(29, 46):
        rx = crock_rx(y)
        for x in range(3, 29):
            dx = x - 15.5
            if y >= 42:
                # Rounded 3/4 elliptical base contour
                nx = dx / 10.2
                ny = (y - 42.0) / 3.2
                if nx * nx + ny * ny > 1.0:
                    continue
                is_bot_edge = ((dx / 10.2) ** 2 + ((y + 1 - 42.0) / 3.2) ** 2 > 1.0)
            else:
                if abs(dx) > rx:
                    continue
                is_bot_edge = False

            is_side_edge = (abs(dx - 1) > rx) or (abs(dx + 1) > rx)
            if is_side_edge or is_bot_edge:
                pset(img, x, y, PAL["red"][0] if dx < 0 else PAL["maple"][0])
                continue

            nx = dx / rx
            if nx < -0.75:
                col = PAL["red"][2]
            elif nx < -0.52:
                col = PAL["red"][4]
            elif nx < -0.26:
                col = PAL["red"][5]
            elif nx < 0.18:
                col = PAL["red"][3]
            elif nx < 0.56:
                col = PAL["red"][2]
            elif nx < 0.82:
                col = PAL["red"][1] if y < 41 else PAL["maple"][1]
            else:
                col = PAL["brick"][2]

            # Ceramic specular highlight streak on top-left belly
            if -0.45 <= nx <= -0.32 and 35 <= y <= 37:
                col = PAL["aka"][7]

            # Incised curved potter's band around mid-belly
            curve_y = int(round(37.2 + 2.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y == curve_y:
                col = PAL["maple"][1] if nx >= 0 else PAL["red"][1]
            elif y == curve_y + 1:
                col = PAL["red"][5] if nx < -0.1 else (PAL["red"][4] if nx < 0.35 else PAL["red"][2])

            # Shadow tuck directly beneath the rolled rim
            rim_under_y = int(round(30.4 + 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y == rim_under_y:
                col = PAL["maple"][1] if nx > -0.2 else PAL["red"][1]

            pset(img, x, y, col)

    # Small side ear/lug handles on the red crock (x = 3..4 and x = 27..28, y = 34..37)
    for hy in range(34, 38):
        pset(img, 3, hy, PAL["red"][0])
        pset(img, 4, hy, PAL["red"][4] if hy <= 35 else PAL["red"][2])
        pset(img, 28, hy, PAL["maple"][0])
        pset(img, 27, hy, PAL["red"][2] if hy <= 35 else PAL["maple"][1])
    pset(img, 4, 33, PAL["red"][0])
    pset(img, 4, 38, PAL["red"][0])
    pset(img, 27, 33, PAL["maple"][0])
    pset(img, 27, 38, PAL["maple"][0])

    # 3) Crock top rolled rim (back arc) & dark interior mouth (y = 25..33)
    def draw_crock_rim(front_only: bool) -> None:
        for y in range(25, 34):
            if front_only and y < 30:
                continue
            for x in range(4, 28):
                onx = (x - 15.5) / 11.4
                ony = (y - 29.0) / 4.1
                od2 = onx * onx + ony * ony
                if od2 > 1.0:
                    continue

                inx = (x - 15.5) / 8.7
                iny = (y - 29.2) / 2.5
                id2 = inx * inx + iny * iny

                if id2 <= 1.0:
                    if not front_only:
                        # Deep shadowed interior hollow of crock
                        if inx > 0.35 and iny < 0.2:
                            pset(img, x, y, PAL["maple"][1])
                        elif inx > 0.6:
                            pset(img, x, y, PAL["red"][1])
                        else:
                            pset(img, x, y, PAL["ink"][0])
                    continue

                if front_only and y == 30 and abs(x - 15.5) < 7.8:
                    continue

                # Outer boundary check for rolled ceramic rim
                is_outer = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    tnx = (x + ox - 15.5) / 11.4
                    tny = (y + oy - 29.0) / 4.1
                    if tnx * tnx + tny * tny > 1.0:
                        if not front_only or oy >= 0 or abs(x - 15.5) > 9.5:
                            is_outer = True
                            break

                is_inner = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    tinx = (x + ox - 15.5) / 8.7
                    tiny = (y + oy - 29.2) / 2.5
                    if tinx * tinx + tiny * tiny <= 1.0:
                        is_inner = True
                        break

                if is_outer:
                    if front_only and oy > 0 and y >= 32:
                        pset(img, x, y, PAL["maple"][0] if x >= 16 else PAL["red"][0])
                    elif not front_only:
                        pset(img, x, y, PAL["red"][0] if x < 16 else PAL["maple"][0])
                    else:
                        pset(img, x, y, PAL["red"][0] if x < 16 else PAL["maple"][0])
                elif is_inner and y >= 30:
                    pset(img, x, y, PAL["red"][1] if x >= 15 else PAL["red"][2])
                else:
                    if x < 12 and y <= 30:
                        col = PAL["aka"][7] if (x in (8, 9) and y == 28) else PAL["red"][5]
                    elif x < 18:
                        col = PAL["red"][5] if y >= 31 and x < 15 else PAL["red"][4]
                    elif x < 23:
                        col = PAL["red"][3]
                    else:
                        col = PAL["red"][2] if y <= 30 else PAL["red"][1]
                    pset(img, x, y, col)

    draw_crock_rim(front_only=False)

    # 4) Three thick bamboo flutes of unequal height leaning from the crock
    # Center-back tallest flute (gold bamboo)
    _draw_bamboo_flute(
        img,
        x_top=15.0,
        y_top=2,
        x_bot=15.5,
        y_bot=31,
        nodes_y=[11, 22],
        bind_y=6,
        holes_y=[8, 14, 18, 24],
        variant="gold",
    )

    # Left medium-tall leaning flute (seasoned olive-gold bamboo)
    _draw_bamboo_flute(
        img,
        x_top=6.5,
        y_top=7,
        x_bot=10.5,
        y_bot=31,
        nodes_y=[16, 26],
        bind_y=11,
        holes_y=[13, 18, 22],
        variant="olive",
    )

    # Right shorter leaning flute (warm toasted amber bamboo)
    _draw_bamboo_flute(
        img,
        x_top=24.5,
        y_top=12,
        x_bot=20.5,
        y_bot=31,
        nodes_y=[19, 28],
        bind_y=15,
        holes_y=[16, 21, 25],
        variant="amber",
    )

    # 5) Front lip of the red crock overlapping the flute bases
    draw_crock_rim(front_only=True)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-fluted-tart-shell-stack (32x16)
# ---------------------------------------------------------------------------
def draw_fluted_tart_shell_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1) Ground contact shadow + 3/4 dark wooden baking board with side paddle handle
    hline(img, 3, 25, 15, PAL["ink"][0])
    pset(img, 2, 14, PAL["asphalt"][0])
    pset(img, 25, 14, PAL["ink"][0])
    hline(img, 26, 30, 13, PAL["ink"][0])

    # Right side board handle with hanging hole (x = 25..30, y = 8..12)
    hline(img, 25, 29, 8, PAL["darkwood"][0])
    vline(img, 30, 9, 11, PAL["darkwood"][0])
    hline(img, 25, 29, 12, PAL["darkwood"][0])
    for y in (9, 10):
        for x in range(25, 30):
            pset(img, x, y, PAL["darkwood"][2] if x < 28 else PAL["darkwood"][1])
    hline(img, 25, 29, 11, PAL["darkwood"][3])
    pset(img, 29, 11, PAL["darkwood"][1])
    # Peg hole in handle
    pset(img, 28, 9, PAL["darkwood"][0])
    pset(img, 28, 10, PAL["ink"][0])

    # Main baking board top surface (y = 6..12) + front bevel & thickness (y = 13..15)
    hline(img, 3, 23, 6, PAL["darkwood"][0])
    pset(img, 2, 7, PAL["darkwood"][0])
    pset(img, 24, 7, PAL["darkwood"][0])
    vline(img, 1, 8, 13, PAL["darkwood"][0])
    pset(img, 25, 8, PAL["darkwood"][0])
    pset(img, 25, 13, PAL["darkwood"][0])

    for y in range(7, 13):
        x0 = 3 if y == 7 else 2
        x1 = 23 if y == 7 else 24
        for x in range(x0, x1 + 1):
            if x == 2:
                col = PAL["darkwood"][4]
            elif x >= 20 and y >= 9:
                col = PAL["darkwood"][1]
            elif (y == 8 and 4 <= x <= 8) or (y == 10 and 3 <= x <= 6):
                col = PAL["darkwood"][3]
            else:
                col = PAL["darkwood"][2]
            pset(img, x, y, col)

    # Front top bevel highlight (y = 13), front face (y = 14), bottom outline (y = 15)
    for x in range(2, 25):
        pset(img, x, 13, PAL["darkwood"][4] if x <= 11 else PAL["darkwood"][3])
        if x in (2, 24):
            pset(img, x, 14, PAL["darkwood"][0])
        else:
            pset(img, x, 14, PAL["darkwood"][2] if x <= 12 else PAL["darkwood"][1])
    hline(img, 3, 23, 15, PAL["darkwood"][0])

    # Cast shadow of tart stack onto the right side of the dark board
    for sy in range(10, 14):
        for sx in range(20, 25):
            if sx <= 23 or sy < 13:
                pset(img, sx, sy, PAL["darkwood"][0] if sx <= 22 else PAL["darkwood"][1])

    cx = 13

    def scallop_rim_color(dx: int, is_lobe: bool) -> tuple[int, int, int, int]:
        if is_lobe:
            if dx <= -2:
                return PAL["yellow"][5]
            if dx <= 4:
                return PAL["yellow"][4]
            return PAL["yellow"][3]
        if dx <= 0:
            return PAL["orange"][3]
        return PAL["yellow"][2]

    # 2) Shell 1 (Bottom golden tart shell, widest & stepping furthest forward: x = 3..23)
    for x in range(3, 24):
        dx = x - cx
        if abs(dx) == 10:
            vline(img, x, 8, 10, PAL["yellow"][0])
            continue

        yb1 = int(round(8.8 + 2.5 * math.sqrt(max(0.0, 1.0 - (dx / 10.2) ** 2))))
        lobe1 = ((x + 0) % 3) != 0

        # Fill interior backing so upper shell sits cleanly without gaps
        for y in range(7, yb1):
            pset(img, x, y, PAL["yellow"][2])

        # Stepping-out scalloped rim at yb1
        pset(img, x, yb1, scallop_rim_color(dx, lobe1))

        # Short fluted crust base wall at yb1 + 1 and dark pastry outline at yb1 + 2
        if lobe1:
            wall_c = PAL["yellow"][3] if dx < -1 else (PAL["orange"][3] if dx <= 4 else PAL["yellow"][2])
            pset(img, x, yb1 + 1, wall_c)
            pset(img, x, yb1 + 2, PAL["yellow"][0])
        else:
            pset(img, x, yb1 + 1, PAL["orange"][1] if dx <= 2 else PAL["yellow"][1])
            pset(img, x, yb1 + 2, PAL["yellow"][0] if abs(dx) <= 6 else PAL["darkwood"][0])

    # 3) Shell 2 (Middle nested golden tart shell, stepping out between Shell 3 & Shell 1: x = 4..22)
    for x in range(4, 23):
        dx = x - cx
        if abs(dx) == 9:
            vline(img, x, 6, 8, PAL["yellow"][0])
            continue

        yb2 = int(round(6.8 + 2.35 * math.sqrt(max(0.0, 1.0 - (dx / 9.2) ** 2))))
        lobe2 = ((x + 1) % 3) != 0

        for y in range(5, yb2):
            pset(img, x, y, PAL["yellow"][2])

        # Bright wavy scalloped rim at yb2
        pset(img, x, yb2, scallop_rim_color(dx, lobe2))
        # Crisp dark nesting shadow line separating Shell 2 from Shell 1 below
        pset(img, x, yb2 + 1, PAL["yellow"][0] if lobe2 else PAL["orange"][0])

    # 4) Shell 3 (Top nested golden tart shell with concave fluted hollow exposed: x = 5..21)
    for x in range(5, 22):
        dx = x - cx
        lobe3 = ((x + 2) % 3) != 0

        if abs(dx) == 8:
            vline(img, x, 3, 5, PAL["yellow"][0])
            continue

        arc = math.sqrt(max(0.0, 1.0 - (dx / 8.1) ** 2))
        yt3 = int(round(3.5 - 2.5 * arc))
        yb3 = int(round(4.6 + 2.45 * arc))

        # Back scalloped top outline + back scalloped rim
        top_out_y = max(0, yt3 - 1) if (lobe3 and abs(dx) <= 5) else yt3
        pset(img, x, top_out_y, PAL["yellow"][0])
        rim_back_y = top_out_y + 1
        pset(img, x, rim_back_y, scallop_rim_color(dx, lobe3))

        # Exposed interior concave hollow: fluted side/back wall + empty baked pastry floor
        for y in range(rim_back_y + 1, yb3):
            # Check if on flat bottom pastry floor ellipse
            fnx = dx / 4.8
            fny = (y - 4.7) / 1.35
            if fnx * fnx + fny * fny <= 1.0:
                if dx <= -2 and y == 4:
                    col = PAL["orange"][2]
                elif dx >= 1:
                    col = PAL["yellow"][4] if (x + y) % 2 == 0 else PAL["yellow"][3]
                else:
                    col = PAL["yellow"][3]
                pset(img, x, y, col)
            else:
                # Inner vertical fluted wall: shaded on top-left, sunlit on right!
                flute_rib = (x % 2 == 0)
                if dx < -1:
                    col = PAL["orange"][2] if flute_rib else PAL["orange"][1]
                elif dx <= 1:
                    col = PAL["yellow"][2] if flute_rib else PAL["orange"][2]
                else:
                    col = PAL["yellow"][4] if flute_rib else PAL["orange"][3]
                pset(img, x, y, col)

        # Front scalloped rim of Top Shell (yb3 - 1 inner lip + yb3 outer scallop)
        if yb3 - 1 > rim_back_y:
            if abs(dx) >= 6:
                pset(img, x, yb3 - 1, scallop_rim_color(dx, lobe3))
            elif lobe3 and yb3 >= 7:
                pset(img, x, yb3 - 1, PAL["yellow"][5] if dx <= 0 else PAL["yellow"][4])

        pset(img, x, yb3, scallop_rim_color(dx, lobe3))
        # Dark separation shadow crease under Shell 3's front scalloped rim
        pset(img, x, yb3 + 1, PAL["yellow"][0] if lobe3 else PAL["orange"][0])

    # Tiny fork-docking prick marks on the exposed empty golden tart floor
    for px, py in ((10, 5), (13, 4), (16, 5)):
        pset(img, px, py, PAL["orange"][2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(16034)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-gingham-jam-jar-sled", (48, 32), draw_gingham_jam_jar_sled()),
        ("fa-bamboo-flute-bundle-bin", (32, 48), draw_bamboo_flute_bundle_bin()),
        ("fa-fluted-tart-shell-stack", (32, 16), draw_fluted_tart_shell_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()