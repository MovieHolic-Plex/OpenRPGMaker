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


HEX_RGBA: dict[str, tuple[int, int, int, int]] = {}
VALID_RGB: set[tuple[int, int, int]] = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _rgb = hex_to_rgb(_hex)
        VALID_RGB.add(_rgb)
        HEX_RGBA[_hex] = (_rgb[0], _rgb[1], _rgb[2], 255)


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), HEX_RGBA[color_hex])


def hline(img: Image.Image, x0: int, x1: int, y: int, color_hex: str) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color_hex)


def vline(img: Image.Image, x: int, y0: int, y1: int, color_hex: str) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color_hex)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color_hex: str) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=HEX_RGBA[color_hex])


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_triangle_cushion() -> Image.Image:
    """32x16: Thick triangular blue floor cushion supporting an open cream book
    on its sloping side, with the red cover hooked over a padded front lip."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    B = PALETTE["blue"]
    C = PALETTE["cream"]
    R = PALETTE["red"]
    S = PALETTE["asphalt"]

    # Soft opaque contact shadow under the front base
    hline(img, 4, 27, 15, S[1])
    hline(img, 6, 25, 15, S[0])
    px(img, 2, 14, S[1])
    px(img, 29, 14, S[1])

    # Triangular blue floor cushion: rounded peak at top tapering out to wide front bolster
    # Row y=1: top rounded apex outline
    hline(img, 11, 20, 1, B[0])

    # Row y=2: thick 3/4 top crest plane of the triangular wedge
    px(img, 9, 2, B[0])
    px(img, 10, 2, B[0])
    hline(img, 11, 16, 2, B[5])
    hline(img, 17, 20, 2, B[4])
    px(img, 21, 2, B[0])
    px(img, 22, 2, B[0])

    # Rows y=3..9: 45-degree stepped triangular wedge sloping down toward front lip
    for y in range(3, 10):
        xl = 11 - y  # y=3 -> 8, y=9 -> 2
        xr = 20 + y  # y=3 -> 23, y=9 -> 29
        px(img, xl, y, B[0])
        px(img, xr, y, B[0])

        # Left sunlit 3D side gusset & piping seam
        px(img, xl + 1, y, B[4] if y < 8 else B[3])
        if xl + 2 < xr:
            px(img, xl + 2, y, B[5])  # bright top-left piping ridge

        # Main sloping cushion surface
        for x in range(xl + 3, xr - 2):
            if y == 3:
                px(img, x, y, B[5] if x < 16 else B[4])
            else:
                px(img, x, y, B[4] if x < 14 else B[3])

        # Right shaded 3D side gusset & piping seam
        if xr - 2 > xl + 2:
            px(img, xr - 2, y, B[1])  # shaded right piping seam
        if xr - 1 > xl:
            px(img, xr - 1, y, B[2])

    # Subtle tuft details on the visible blue side slopes
    px(img, 6, 8, B[2])
    px(img, 5, 8, B[4])
    px(img, 25, 8, B[1])

    # Row y=10: deep bolster trough behind the padded front lip
    px(img, 1, 10, B[0])
    px(img, 2, 10, B[4])
    px(img, 3, 10, B[3])
    hline(img, 4, 27, 10, B[1])
    px(img, 28, 10, B[2])
    px(img, 29, 10, B[2])
    px(img, 30, 10, B[0])

    # Row y=11: upper highlight plane of the padded front lip
    px(img, 1, 11, B[0])
    hline(img, 2, 16, 11, B[5])
    hline(img, 17, 28, 11, B[4])
    px(img, 29, 11, B[3])
    px(img, 30, 11, B[0])

    # Row y=12: rounded front face of the padded front lip
    px(img, 1, 12, B[0])
    hline(img, 2, 10, 12, B[4])
    hline(img, 11, 22, 12, B[3])
    hline(img, 23, 29, 12, B[2])
    px(img, 30, 12, B[0])
    # End bolster pleat accents
    px(img, 4, 12, B[3])
    px(img, 27, 12, B[1])

    # Row y=13: shaded lower front under-roll of the cushion
    px(img, 2, 13, B[0])
    hline(img, 3, 9, 13, B[2])
    hline(img, 10, 28, 13, B[1])
    px(img, 29, 13, B[0])

    # Row y=14: bottom material outline of the blue cushion
    hline(img, 3, 28, 14, B[0])

    # Open cream book resting on the sloping side (x=8..23, y=4..10)
    # Gull-wing top page arch & red spine headcap at y=4
    hline(img, 10, 14, 4, C[1])
    px(img, 15, 4, R[1])
    px(img, 16, 4, R[0])
    hline(img, 17, 21, 4, C[0])

    # Red hardcover outer edges flanking the open cream pages (y=5..10)
    for y in range(5, 11):
        px(img, 8, y, R[0])
        px(img, 9, y, R[4] if y < 8 else R[3])
        px(img, 22, y, R[2] if y < 9 else R[1])
        px(img, 23, y, R[0])

    # Left and right open cream pages (y=5..9)
    for y in range(5, 10):
        # Left page (x=10..15), top-left lit
        px(img, 10, y, C[5])
        hline(img, 11, 13, y, C[6])
        px(img, 14, y, C[5])
        px(img, 15, y, C[3])  # center gutter left slope
        # Right page (x=16..21), slightly shaded
        px(img, 16, y, C[2])  # center gutter shadow
        hline(img, 17, 19, y, C[5])
        px(img, 20, y, C[4])
        px(img, 21, y, C[3])

    # Tiny readable text lines on both pages
    hline(img, 11, 13, 6, C[3])
    hline(img, 11, 14, 8, C[3])
    hline(img, 17, 20, 6, C[2])
    hline(img, 17, 19, 8, C[2])

    # Bottom cream page-block thickness tucked behind the front lip (y=9..10)
    hline(img, 10, 14, 9, C[4])
    px(img, 15, 9, C[2])
    px(img, 16, 9, C[1])
    hline(img, 17, 21, 9, C[3])

    hline(img, 10, 14, 10, C[2])
    px(img, 15, 10, C[0])
    px(img, 16, 10, C[0])
    hline(img, 17, 21, 10, C[1])

    # Red book cover hooked up and over the blue padded front lip (y=11..13)
    # y=11: bright bend as the red cover hooks over the top crest of the front lip
    px(img, 8, 11, R[0])
    hline(img, 9, 14, 11, R[5])
    px(img, 15, 11, R[3])
    px(img, 16, 11, R[2])
    hline(img, 17, 22, 11, R[4])
    px(img, 23, 11, R[0])

    # y=12: front overhang of the hooked red cover hanging down the front face of the lip
    px(img, 8, 12, R[0])
    hline(img, 9, 13, 12, R[3])
    px(img, 14, 12, R[4])
    px(img, 15, 12, R[3])
    px(img, 16, 12, R[2])
    px(img, 17, 12, R[3])
    hline(img, 18, 22, 12, R[2])
    px(img, 23, 12, R[0])

    # y=13: crisp bottom outline of the hooked red cover & central spine tab on the blue lip
    hline(img, 9, 13, 13, R[0])
    px(img, 14, 13, R[0])
    px(img, 15, 13, R[2])
    px(img, 16, 13, R[1])
    px(img, 17, 13, R[0])
    hline(img, 18, 22, 13, R[0])
    hline(img, 15, 16, 14, R[0])

    return img


def draw_ink_jug_cradle() -> Image.Image:
    """32x32: Squat black ink jug tipping forward between two oak uprights,
    with its broad pouring lip poised above a white catch bowl in the base."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PALETTE["wood"]
    K = PALETTE["kuro"]
    INK = PALETTE["ink"]
    WH = PALETTE["white"]
    ST = PALETTE["steel"]
    S = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under the oak cradle base
    hline(img, 3, 28, 30, S[0])
    px(img, 2, 30, S[1])
    px(img, 29, 30, S[1])
    hline(img, 4, 8, 31, S[0])
    hline(img, 9, 22, 31, S[1])
    hline(img, 23, 27, 31, S[0])

    # 2. Sturdy oak base platform in 3/4 top-down (top plane y=18..24, front apron y=25..29)
    hline(img, 3, 28, 18, W[0])
    for y in range(19, 25):
        px(img, 2, y, W[0])
        px(img, 29, y, W[0])
        for x in range(3, 29):
            if x < 11 and y < 22:
                shade = W[5]
            elif x > 22:
                shade = W[3]
            else:
                shade = W[4]
            px(img, x, y, shade)

    # Woodgrain texture & interior recess shadow on oak base deck
    hline(img, 5, 10, 20, W[4])
    hline(img, 20, 26, 22, W[2])
    hline(img, 9, 22, 19, W[2])
    hline(img, 8, 23, 23, W[3])

    # Front bevel edge of oak base (y=25)
    px(img, 2, 25, W[0])
    hline(img, 3, 10, 25, W[6])
    hline(img, 11, 20, 25, W[2])
    hline(img, 21, 28, 25, W[5])
    px(img, 29, 25, W[0])

    # Front vertical oak apron (y=26..28)
    for y in range(26, 29):
        px(img, 2, y, W[0])
        px(img, 29, y, W[0])
        for x in range(3, 29):
            if y == 27 and 5 <= x <= 26:
                px(img, x, y, W[2] if x < 16 else W[1])
            elif x < 11:
                px(img, x, y, W[4])
            elif x < 21:
                px(img, x, y, W[3])
            else:
                px(img, x, y, W[2])

    # Bottom outline of main plinth + corner oak block feet (y=29..30)
    hline(img, 3, 28, 29, W[0])
    hline(img, 4, 7, 29, W[3])
    px(img, 3, 29, W[0])
    px(img, 8, 29, W[0])
    hline(img, 3, 7, 30, W[0])

    hline(img, 24, 27, 29, W[2])
    px(img, 23, 29, W[0])
    px(img, 28, 29, W[0])
    hline(img, 24, 28, 30, W[0])

    # 3. Rear oak cross-stretcher connecting the two uprights (y=15..18)
    hline(img, 7, 24, 15, W[0])
    hline(img, 7, 24, 16, W[4])
    hline(img, 7, 24, 17, W[2])
    hline(img, 7, 24, 18, W[1])

    # 4. Two tall oak uprights (Left: x=3..7, Right: x=24..28, y=5..23)
    # Left upright top plane (y=5..7)
    hline(img, 3, 7, 5, W[0])
    px(img, 3, 6, W[0])
    px(img, 4, 6, W[6])
    px(img, 5, 6, W[6])
    px(img, 6, 6, W[5])
    px(img, 7, 6, W[0])
    px(img, 3, 7, W[0])
    hline(img, 4, 6, 7, W[6])
    px(img, 7, 7, W[0])

    # Left upright front vertical face (y=8..22) + mortise seam (y=23)
    for y in range(8, 23):
        px(img, 3, y, W[0])
        px(img, 4, y, W[5] if y % 5 != 0 else W[4])
        px(img, 5, y, W[4])
        px(img, 6, y, W[3])
        px(img, 7, y, W[0])
    hline(img, 3, 7, 23, W[0])
    vline(img, 8, 21, 23, W[2])

    # Right upright top plane (y=5..7)
    hline(img, 24, 28, 5, W[0])
    px(img, 24, 6, W[0])
    px(img, 25, 6, W[5])
    px(img, 26, 6, W[5])
    px(img, 27, 6, W[4])
    px(img, 28, 6, W[0])
    px(img, 24, 7, W[0])
    hline(img, 25, 27, 7, W[5])
    px(img, 28, 7, W[0])

    # Right upright front vertical face (y=8..22) + mortise seam (y=23)
    for y in range(8, 23):
        px(img, 24, y, W[0])
        px(img, 25, y, W[4])
        px(img, 26, y, W[3] if y % 6 != 0 else W[2])
        px(img, 27, y, W[2])
        px(img, 28, y, W[0])
    hline(img, 24, 28, 23, W[0])

    # Steel pivot bearings & trunnion axles supporting the tipping jug (y=9..12)
    rect(img, 5, 9, 7, 12, ST[0])
    px(img, 5, 10, ST[5])
    px(img, 6, 10, ST[4])
    px(img, 5, 11, ST[3])
    px(img, 6, 11, ST[2])
    px(img, 7, 10, ST[5])
    px(img, 8, 10, ST[4])
    px(img, 7, 11, ST[2])
    px(img, 8, 11, ST[0])

    rect(img, 24, 9, 26, 12, ST[0])
    px(img, 25, 10, ST[4])
    px(img, 26, 10, ST[3])
    px(img, 25, 11, ST[2])
    px(img, 26, 11, ST[1])
    px(img, 23, 10, ST[4])
    px(img, 24, 10, ST[3])
    px(img, 23, 11, ST[0])
    px(img, 24, 11, ST[2])

    # 5. White catch bowl nestled into the front-center of the oak base (x=9..22, y=19..27)
    # Top oval opening & rim (y=19..24)
    hline(img, 12, 19, 19, WH[0])

    hline(img, 10, 11, 20, WH[0])
    hline(img, 12, 19, 20, WH[5])
    hline(img, 20, 21, 20, WH[0])

    px(img, 9, 21, WH[0])
    px(img, 10, 21, WH[6])
    hline(img, 11, 13, 21, WH[2])  # shaded top-left inner wall
    hline(img, 14, 17, 21, INK[0])  # caught ink pool inside bowl
    hline(img, 18, 20, 21, WH[4])  # lit bottom-right inner wall
    px(img, 21, 21, WH[5])
    px(img, 22, 21, WH[0])

    px(img, 9, 22, WH[0])
    px(img, 10, 22, WH[6])
    hline(img, 11, 12, 22, WH[3])
    hline(img, 13, 18, 22, INK[0])
    px(img, 14, 22, K[5])  # wet glint on caught ink puddle
    px(img, 17, 22, INK[1])
    hline(img, 19, 20, 22, WH[5])
    px(img, 21, 22, WH[4])
    px(img, 22, 22, WH[0])

    px(img, 9, 23, WH[0])
    hline(img, 10, 11, 23, WH[6])
    hline(img, 12, 19, 23, WH[4])
    hline(img, 14, 17, 23, WH[3])
    hline(img, 20, 21, 23, WH[5])
    px(img, 22, 23, WH[0])

    # Crisp front porcelain rim (y=24)
    px(img, 10, 24, WH[0])
    hline(img, 11, 16, 24, WH[6])
    hline(img, 17, 20, 24, WH[5])
    px(img, 21, 24, WH[0])

    # Rounded front exterior belly of the white catch bowl set into the base (y=25..27)
    px(img, 10, 25, WH[0])
    hline(img, 11, 14, 25, WH[5])
    hline(img, 15, 18, 25, WH[4])
    hline(img, 19, 20, 25, WH[2])
    px(img, 21, 25, WH[0])

    px(img, 11, 26, WH[0])
    hline(img, 12, 14, 26, WH[4])
    hline(img, 15, 17, 26, WH[3])
    hline(img, 18, 19, 26, WH[1])
    px(img, 20, 26, WH[0])

    hline(img, 12, 19, 27, WH[0])
    # Subtle bowl shadow on the oak front apron
    hline(img, 12, 19, 28, W[1])

    # 6. Squat black ink jug tipping forward (x=8..23, y=2..17)
    # Upper-rear loop handle kicked high by the forward tilt (y=2..3)
    hline(img, 14, 17, 2, K[0])
    px(img, 13, 3, K[0])
    px(img, 14, 3, K[5])
    px(img, 15, 3, K[4])
    px(img, 16, 3, K[3])
    px(img, 17, 3, K[2])
    px(img, 18, 3, K[0])

    # Bulbous squat stoneware body (y=3..13, 16px wide across x=8..23)
    body_spans = {
        3: (12, 19),
        4: (10, 21),
        5: (9, 22),
        6: (8, 23),
        7: (8, 23),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (10, 21),
        13: (11, 20),
    }
    for y, (xl, xr) in body_spans.items():
        px(img, xl, y, K[0])
        px(img, xr, y, K[0])
        for x in range(xl + 1, xr):
            # Radial top-left lighting on glossy black stoneware dome
            dx = x - 12.5
            dy = (y - 6.0) * 1.25
            dist = math.hypot(dx, dy)
            if dist < 2.0:
                shade = K[7]
            elif dist < 3.6:
                shade = K[6]
            elif dist < 5.4:
                shade = K[5]
            elif dist < 7.2:
                shade = K[4]
            elif dist < 9.0:
                shade = K[3]
            elif dist < 10.8:
                shade = K[2]
            else:
                shade = K[1]
            px(img, x, y, shade)

    # Forward-tilted glazed shoulder rib curving downward toward center
    px(img, 9, 8, K[4])
    px(img, 10, 8, K[5])
    px(img, 21, 8, K[2])
    px(img, 22, 8, K[1])
    hline(img, 11, 14, 9, K[5])
    hline(img, 17, 20, 9, K[3])

    # Underside outline of squat belly flanks
    hline(img, 10, 11, 13, K[0])
    hline(img, 20, 21, 13, K[0])

    # Forward-tipped collar & broad pouring lip (x=11..20, y=10..17), poised above y=19 bowl
    # Upper collar crease and rim (y=10..11)
    hline(img, 12, 19, 10, K[1])
    px(img, 11, 11, K[0])
    hline(img, 12, 15, 11, K[6])
    hline(img, 16, 19, 11, K[4])
    px(img, 20, 11, K[0])

    # Wide tilted mouth revealing dark liquid ink surging into the broad pouring lip (y=12..15)
    for y in range(12, 16):
        px(img, 11, y, K[0])
        px(img, 12, y, K[6] if y < 15 else K[5])  # thick left flared lip wall
        hline(img, 13, 18, y, INK[0])  # dark ink inside broad throat
        px(img, 19, y, K[4] if y < 15 else K[3])  # thick right flared lip wall
        px(img, 20, y, K[0])

    # Subtle ink surface sheen inside the tilted pouring channel
    hline(img, 14, 17, 13, INK[1])
    px(img, 14, 14, INK[2])
    hline(img, 14, 17, 15, INK[1])

    # Broad flared front edge of the pouring lip (y=16, 8px broad across x=12..19)
    px(img, 12, 16, K[0])
    px(img, 13, 16, K[7])
    px(img, 14, 16, K[6])
    px(img, 15, 16, INK[0])  # ink bead poised right at center of lip
    px(img, 16, 16, INK[1])
    px(img, 17, 16, K[5])
    px(img, 18, 16, K[4])
    px(img, 19, 16, K[0])

    # Shaded ceramic underside & crisp bottom outline of the broad pouring lip (y=17)
    # Leaves y=18 as a clean 1px gap poised directly above the white catch bowl at y=19
    hline(img, 13, 18, 17, K[0])
    px(img, 15, 17, INK[0])  # poised ink droplet tip at the lip edge

    return img


def draw_crescent_sofa() -> Image.Image:
    """48x32: Crescent-shaped moss-green sofa with a low curved back and
    a thick upright volume tucked into each squared-off arm."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    M = PALETTE["moss"]
    W = PALETTE["wood"]
    R = PALETTE["red"]
    BL = PALETTE["blue"]
    C = PALETTE["cream"]
    Y = PALETTE["yellow"]
    S = PALETTE["asphalt"]

    # Smooth monotonic crescent top curve y_back for idx = 0..22 from center x=23.5
    # Run lengths: 4, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1
    back_offsets = [
        2, 2, 2, 2,
        3, 3, 3,
        4, 4, 4,
        5, 5,
        6, 6,
        7, 7,
        8, 8,
        9, 9,
        10,
        11,
        12,
    ]
    # Concave front curve offsets for center section idx = 0..11 (x=12..35)
    # Run lengths: 4, 3, 3, 2
    front_offsets = [
        0, 0, 0, 0,
        1, 1, 1,
        2, 2, 2,
        3, 3,
    ]

    # 1. Curved center section (x=12..35): crescent low back, plush curved seat, wood base rail
    for x in range(12, 36):
        idx = int(abs(x - 23.5) - 0.5)
        yb = back_offsets[idx]
        fd = front_offsets[idx]

        # Top-left directional lighting across convex top vs concave inner backrest
        is_left = x < 24
        is_far_right = x > 30

        # Outer back outline
        px(img, x, yb, M[0])

        # Rounded top plane of the low curved backrest (3px deep)
        px(img, x, yb + 1, M[5] if is_left else M[4])
        px(img, x, yb + 2, M[5] if x < 20 else (M[4] if x < 31 else M[3]))
        px(img, x, yb + 3, M[4] if x < 28 else M[3])

        # Inner rim crease between backrest top plane and inner face
        px(img, x, yb + 4, M[1])

        # Low curved backrest inner vertical face (4px tall: yb+5 .. yb+8)
        # Concave lighting: inner left curve faces slightly right (midtone), inner right catches top-left light
        inner_back_shade = M[3] if x < 19 else (M[4] if x < 30 else M[3])
        for y in range(yb + 5, yb + 9):
            px(img, x, y, inner_back_shade)
        px(img, x, yb + 8, M[2])

        # Crease between backrest and seat cushions
        y_crease = yb + 9
        px(img, x, y_crease, M[1])

        # Deep curved seat cushion top plane (y_crease+1 .. 16+fd)
        y_seat_front = 16 + fd
        for y in range(y_crease + 1, y_seat_front):
            if y == y_crease + 1:
                px(img, x, y, M[3])
            else:
                px(img, x, y, M[4] if not is_far_right else M[3])

        # Plush front roll highlight of curved seat cushions
        px(img, x, y_seat_front, M[5] if x < 29 else M[4])

        # Seat cushion front face & lower upholstered apron (5px tall)
        px(img, x, y_seat_front + 1, M[3] if not is_far_right else M[2])
        px(img, x, y_seat_front + 2, M[3] if x < 22 else M[2])
        px(img, x, y_seat_front + 3, M[1])  # horizontal piping seam
        px(img, x, y_seat_front + 4, M[2] if x < 26 else M[1])
        px(img, x, y_seat_front + 5, M[1])

        # Upholstery bottom outline
        y_moss_bot = 22 + fd
        px(img, x, y_moss_bot, M[0])

        # Curved dark oak base rail + bottom outline + soft contact shadow
        px(img, x, y_moss_bot + 1, W[3] if is_left else W[2])
        px(img, x, y_moss_bot + 2, W[0])
        px(img, x, y_moss_bot + 3, S[0])

    # Curved cushion division seams (3 radial segments across x=12..35: seams at x=19 and x=28)
    for sx in (19, 28):
        idx = int(abs(sx - 23.5) - 0.5)
        yb = back_offsets[idx]
        fd = front_offsets[idx]
        # Backrest vertical piping seam
        for y in range(yb + 5, yb + 9):
            px(img, sx, y, M[2])
        # Seat cushion radial seam
        for y in range(yb + 10, 16 + fd + 3):
            px(img, sx, y, M[2] if y <= 16 + fd else M[1])
        # Subtle highlight beside seam
        px(img, sx + 1, 16 + fd, M[5])

    # Armrest cast shadow on adjacent ends of the curved seat (x=12 and x=35)
    for y in range(15, 22):
        px(img, 12, y, M[2] if y < 19 else M[1])
    for y in range(15, 20):
        px(img, 35, y, M[2])

    # 2. Squared-off arms (Left: x=1..11, Right: x=36..46) continuing the crescent outer arch
    def draw_squared_arm(x0: int, x1: int, is_left_arm: bool) -> None:
        top_main = M[4] if is_left_arm else M[3]
        top_hi = M[5] if is_left_arm else M[4]
        front_main = M[3] if is_left_arm else M[2]
        front_shade = M[2] if is_left_arm else M[1]

        # Contact shadow & squared-off oak block foot (y=28..30)
        hline(img, x0 + 1, x1 - 1, 30, S[0])
        px(img, x0, 30, S[1])
        px(img, x1, 30, S[1])
        hline(img, x0 + 1, x1 - 1, 28, W[3] if is_left_arm else W[2])
        px(img, x0 + 1, 28, W[0])
        px(img, x1 - 1, 28, W[0])
        hline(img, x0 + 1, x1 - 1, 29, W[0])

        for x in range(x0, x1 + 1):
            idx = int(abs(x - 23.5) - 0.5)
            yb = back_offsets[idx]

            # Outer and inner vertical boundary outlines of the squared-off arm
            if x == x0:
                vline(img, x, yb, 27, M[0])
                continue
            if x == x1:
                # Upper backrest flows into arm with soft crease; front arm block has crisp outline
                px(img, x, yb, M[0])
                vline(img, x, yb + 1, 13, M[1] if not is_left_arm else M[2])
                vline(img, x, 14, 27, M[0])
                continue

            # Back outline along the sweeping crescent outer curve
            px(img, x, yb, M[0])

            # Top plane of the squared-off arm (yb+1 .. 15)
            for y in range(yb + 1, 16):
                if y == yb + 1:
                    px(img, x, y, top_hi)
                else:
                    px(img, x, y, top_main)

            # Crisp horizontal front edge highlight of the squared-off arm (y=16)
            px(img, x, 16, top_hi)

            # Squared-off front vertical block face (y=17..26)
            for y in range(17, 27):
                if y < 23:
                    px(img, x, y, front_main)
                elif y == 23:
                    px(img, x, y, M[1])  # tailored upholstery seam matching center rail
                else:
                    px(img, x, y, front_shade)

            # Bottom outline of moss upholstery (y=27)
            px(img, x, 27, M[0])

        # Subtle vertical highlight on the sunlit left bevel of each squared-off arm
        bevel_x = x0 + 1
        b_idx = int(abs(bevel_x - 23.5) - 0.5)
        for y in range(back_offsets[b_idx] + 1, 23):
            px(img, bevel_x, y, top_hi if y <= 16 else (M[4] if is_left_arm else M[3]))

    draw_squared_arm(1, 11, is_left_arm=True)
    draw_squared_arm(36, 46, is_left_arm=False)

    # 3. Thick upright volume tucked into a tailored book-slot in each squared-off arm
    def draw_tucked_volume(slot_x0: int, book_ramp: list[str]) -> None:
        # slot_x0..slot_x0+4 is 5px wide thick volume; flanked by moss slot walls at slot_x0-1 and slot_x0+5
        vline(img, slot_x0 - 1, 11, 25, M[0])
        vline(img, slot_x0 + 5, 11, 25, M[0])
        # Recessed dark pocket rim behind the book top
        hline(img, slot_x0 - 1, slot_x0 + 5, 10, M[0])

        # Top back cover outline (y=10)
        hline(img, slot_x0, slot_x0 + 4, 10, book_ramp[0])

        # 3/4 top plane of the thick upright volume (y=11..13):
        # Left & right hardcover boards wrapping a 3px thick cream page block
        for y in range(11, 14):
            px(img, slot_x0, y, book_ramp[4])      # left hardcover board top edge
            px(img, slot_x0 + 1, y, C[6])          # cream pages (sunlit left)
            px(img, slot_x0 + 2, y, C[5] if y != 12 else C[4])  # page leaf texture
            px(img, slot_x0 + 3, y, C[3])          # cream pages (shaded right)
            px(img, slot_x0 + 4, y, book_ramp[2])  # right hardcover board top edge

        # Curved top crown of the upright spine (y=14)
        px(img, slot_x0, 14, book_ramp[1])
        px(img, slot_x0 + 1, 14, book_ramp[5])
        px(img, slot_x0 + 2, 14, book_ramp[4])
        px(img, slot_x0 + 3, 14, book_ramp[3])
        px(img, slot_x0 + 4, 14, book_ramp[1])

        # Tall upright spine face (y=15..24, 5px thick) with raised gilded ribs
        for y in range(15, 25):
            if y in (17, 20, 23):
                px(img, slot_x0, y, book_ramp[1])
                px(img, slot_x0 + 1, y, Y[5])
                px(img, slot_x0 + 2, y, Y[4])
                px(img, slot_x0 + 3, y, Y[2])
                px(img, slot_x0 + 4, y, book_ramp[0])
            else:
                px(img, slot_x0, y, book_ramp[1])
                px(img, slot_x0 + 1, y, book_ramp[4])
                px(img, slot_x0 + 2, y, book_ramp[3])
                px(img, slot_x0 + 3, y, book_ramp[2])
                px(img, slot_x0 + 4, y, book_ramp[0])

        # Bottom outline of the upright volume resting on the lower arm sill (y=25)
        hline(img, slot_x0, slot_x0 + 4, 25, book_ramp[0])
        # Subtle contact shadow on the moss sill directly below the volume (y=26)
        hline(img, slot_x0, slot_x0 + 4, 26, M[1])

    # Left squared-off arm (x=1..11): thick crimson volume at x=4..8
    draw_tucked_volume(4, R)
    # Right squared-off arm (x=36..46): thick sapphire volume at x=39..43
    draw_tucked_volume(39, BL)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-triangle-cushion", (32, 16), draw_triangle_cushion()),
        ("fa-library-ink-jug-cradle", (32, 32), draw_ink_jug_cradle()),
        ("fa-library-crescent-sofa", (48, 32), draw_crescent_sofa()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()