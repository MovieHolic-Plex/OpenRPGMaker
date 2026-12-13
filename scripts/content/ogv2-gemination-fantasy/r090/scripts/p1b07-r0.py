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


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def put(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, c)


def vline(img: Image.Image, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, c)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=c)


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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_porters_wedge_lunchbox() -> Image.Image:
    """32x16: Wedge-shaped oak lunch chest tapering to a narrow rear point,
    with a broad hinged front and a loop of red carrying strap folded across the lid."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    W = [col("wood", i) for i in range(7)]
    C5 = col("cedar", 5)
    R = [col("red", i) for i in range(6)]
    S = [col("steel", i) for i in range(7)]
    Y = [col("yellow", i) for i in range(6)]
    A0, A1 = col("asphalt", 0), col("asphalt", 1)

    # 1. Soft opaque contact shadow under broad front and tapering right wall
    hline(img, 5, 23, 15, A0)
    put(img, 4, 15, A1)
    put(img, 24, 15, A1)
    right_shadow = [
        (24, 14, A0), (25, 14, A1),
        (25, 13, A0), (26, 13, A1),
        (26, 12, A0), (27, 12, A1),
        (27, 11, A0), (28, 11, A1),
        (28, 10, A0), (29, 10, A1),
        (29, 9, A0), (30, 9, A1),
        (30, 8, A1),
    ]
    for sx, sy, sc in right_shadow:
        put(img, sx, sy, sc)

    # 2. Receding right oak side wall tapering toward the narrow rear point (x=24..29)
    right_wall_cols = [
        (24, 8, 12, 13),
        (25, 7, 11, 12),
        (26, 6, 10, 11),
        (27, 5, 9, 10),
        (28, 3, 8, 9),
    ]
    for x, yt, yb, y_out in right_wall_cols:
        for y in range(yt, yb + 1):
            shade = W[2] if (x <= 26 and y != (yt + yb) // 2) else W[1]
            put(img, x, y, shade)
        put(img, x, y_out, W[0])
    vline(img, 29, 2, 8, W[0])

    # 3. Broad hinged front face (x=3..23, y=9..14)
    rect(img, 3, 9, 23, 14, W[3])
    vline(img, 3, 9, 14, W[0])
    hline(img, 3, 23, 14, W[0])
    vline(img, 23, 9, 13, W[1])

    # Front oak planks + lid overhang shadow
    hline(img, 4, 7, 9, W[2])
    hline(img, 8, 22, 9, W[1])
    hline(img, 4, 11, 10, W[5])
    hline(img, 12, 18, 10, W[4])
    hline(img, 19, 22, 10, W[3])
    hline(img, 4, 14, 11, W[3])
    hline(img, 15, 22, 11, W[2])
    hline(img, 4, 10, 12, W[4])
    hline(img, 11, 18, 12, W[3])
    hline(img, 19, 22, 12, W[2])
    hline(img, 4, 12, 13, W[3])
    hline(img, 13, 22, 13, W[2])

    # 4. Wedge lid top plane (y=1..8) tapering from broad front (x=2..24) to narrow rear point (x=25..28)
    hline(img, 25, 28, 1, W[0])  # Narrow rear tip outline

    lid_rows = [
        # (y, out_l1, out_l2, fill_l, fill_r, edge_r, edge_r_col)
        (2, 21, 24, 25, 28, 29, W[0]),
        (3, 17, 20, 21, 27, 28, W[1]),
        (4, 13, 16, 17, 26, 27, W[1]),
        (5, 9, 12, 13, 25, 26, W[1]),
        (6, 5, 8, 9, 24, 25, W[1]),
        (7, 2, 4, 5, 23, 24, W[0]),
    ]
    for y, ol1, ol2, fl, fr, er, er_c in lid_rows:
        hline(img, ol1, ol2, y, W[0])
        for x in range(fl, fr + 1):
            if x == fl:
                c = C5 if y >= 6 else W[6]
            elif x <= fl + 2 and y >= 5:
                c = W[6]
            elif x >= fr - 1:
                c = W[3]
            elif y in (3, 5) and (x + y) % 5 == 0:
                c = W[4]
            else:
                c = W[5] if x < (fl + fr) // 2 + 2 else W[4]
            put(img, x, y, c)
        put(img, er, y, er_c)

    # Overhanging front lip of the oak lid (y=8, x=2..24)
    put(img, 2, 8, W[0])
    hline(img, 3, 9, 8, W[6])
    hline(img, 10, 18, 8, W[5])
    hline(img, 19, 22, 8, W[4])
    put(img, 23, 8, W[3])
    put(img, 24, 8, W[0])

    # Subtle oak plank grain lines across lid
    hline(img, 22, 26, 3, W[4])
    hline(img, 15, 24, 5, W[4])
    put(img, 21, 5, W[3])
    put(img, 9, 7, W[4])

    # 5. Broad hinged front hardware: two wrought-steel hinge straps + central brass clasp
    for hx, bright in ((6, True), (19, False)):
        s_hi = S[5] if bright else S[4]
        s_mid = S[4] if bright else S[3]
        s_lo = S[2] if bright else S[1]
        put(img, hx, 7, s_mid)
        put(img, hx + 1, 7, s_lo)
        put(img, hx, 8, s_hi)       # Hinge knuckle barrel at lid lip
        put(img, hx + 1, 8, S[3])
        put(img, hx, 9, S[1])       # Hinge seam crease
        put(img, hx + 1, 9, S[0])
        put(img, hx, 10, s_mid)
        put(img, hx + 1, 10, s_lo)
        put(img, hx, 11, s_hi)      # Rivet glint
        put(img, hx + 1, 11, s_lo)
        put(img, hx, 12, S[3])
        put(img, hx + 1, 12, S[1])
        put(img, hx, 13, S[0])
        put(img, hx + 1, 13, S[0])

    # Central brass lock plate / hasp (x=12..14, y=8..11)
    put(img, 12, 8, Y[3])
    put(img, 13, 8, Y[5])
    put(img, 14, 8, Y[2])
    put(img, 12, 9, Y[2])
    put(img, 13, 9, Y[4])
    put(img, 14, 9, Y[1])
    put(img, 12, 10, Y[3])
    put(img, 13, 10, Y[0])  # Keyhole
    put(img, 14, 10, Y[2])
    put(img, 12, 11, Y[0])
    put(img, 13, 11, Y[1])
    put(img, 14, 11, Y[0])

    # 6. Loop of red carrying strap folded across the oak lid (x=11..24, y=3..7)
    # Rear anchor tab + steel rivet
    put(img, 20, 3, R[1])
    put(img, 21, 3, R[3])
    put(img, 22, 3, R[3])
    put(img, 23, 3, R[1])
    put(img, 22, 4, R[2])
    put(img, 23, 4, S[5])  # Anchor rivet
    put(img, 24, 4, R[0])

    # Upper arm of folded strap loop
    put(img, 14, 4, R[0])
    put(img, 15, 4, R[2])
    put(img, 16, 4, R[4])
    put(img, 17, 4, R[4])
    put(img, 18, 4, R[4])
    put(img, 19, 4, R[3])
    put(img, 20, 4, R[2])
    put(img, 21, 4, R[1])

    # Left folded bend + open oak hole inside the loop (x=15..19, y=5) + right crossing
    put(img, 11, 5, R[0])
    put(img, 12, 5, R[4])
    put(img, 13, 5, R[5])
    put(img, 14, 5, R[3])
    put(img, 15, 5, W[3])  # Oak lid visible through loop interior with cast shadow
    put(img, 16, 5, W[3])
    put(img, 17, 5, W[4])
    put(img, 18, 5, W[4])
    put(img, 19, 5, W[3])
    put(img, 20, 5, R[3])
    put(img, 21, 5, R[4])
    put(img, 22, 5, R[0])

    # Lower arm of folded strap loop
    put(img, 11, 6, R[0])
    put(img, 12, 6, R[3])
    put(img, 13, 6, R[4])
    put(img, 14, 6, R[5])
    put(img, 15, 6, R[4])
    put(img, 16, 6, R[4])
    put(img, 17, 6, R[3])
    put(img, 18, 6, R[3])
    put(img, 19, 6, R[2])
    put(img, 20, 6, R[2])
    put(img, 21, 6, R[0])

    # Bottom strap outline + subtle drop shadow on oak lid
    hline(img, 12, 19, 7, R[0])
    put(img, 20, 7, W[3])

    return img


def draw_lamp_oil_rocker() -> Image.Image:
    """32x32: Flat-sided brass oil jug rocking between two curved wooden cheeks,
    its blunt pouring lip sticking well beyond the left runner."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    Y = [col("yellow", i) for i in range(6)]
    W = [col("wood", i) for i in range(7)]
    C = [col("cedar", i) for i in range(7)]
    A0, A1 = col("asphalt", 0), col("asphalt", 1)

    # 1. Soft opaque contact shadow under the curved wooden runners
    hline(img, 12, 24, 29, A0)
    put(img, 10, 29, A1)
    put(img, 11, 29, A1)
    put(img, 25, 29, A1)
    put(img, 26, 29, A1)
    hline(img, 14, 22, 30, A1)
    hline(img, 12, 24, 28, A1)

    # 2. Rear curved wooden cheek & cross-stretchers (behind the flat-sided brass jug)
    # Rear left runner horn (x=8..11, y=15..19) + cross-stretcher to front left horn (x=7..9)
    rear_left_top = {8: 16, 9: 15, 10: 15, 11: 16}
    rear_left_bot = {8: 19, 9: 20, 10: 21, 11: 21}
    for x, yt in rear_left_top.items():
        yb = rear_left_bot[x]
        put(img, x, yt, W[0])
        for y in range(yt + 1, yb):
            put(img, x, y, W[4] if y == yt + 1 else W[2])
        put(img, x, yb, W[0])
    vline(img, 8, 16, 19, W[0])
    # Left wooden stretcher peg bridging rear cheek (9,17) to front cheek (8,18)
    put(img, 7, 17, W[0])
    put(img, 8, 17, W[4])
    put(img, 9, 17, W[3])

    # Rear right runner horn (x=25..30, y=12..19) + cross-stretcher to front right horn
    rear_right_top = {25: 15, 26: 14, 27: 13, 28: 12, 29: 12, 30: 13}
    rear_right_bot = {25: 20, 26: 20, 27: 19, 28: 18, 29: 17, 30: 16}
    for x, yt in rear_right_top.items():
        yb = rear_right_bot[x]
        put(img, x, yt, W[0])
        for y in range(yt + 1, yb):
            put(img, x, y, W[4] if y == yt + 1 else W[2])
        put(img, x, yb, W[0])
    vline(img, 30, 13, 16, W[0])
    # Right wooden stretcher bar bridging rear cheek (29,15) to front cheek (27,17)
    put(img, 27, 15, W[3])
    put(img, 28, 15, W[4])
    put(img, 28, 16, W[2])
    put(img, 29, 16, W[1])

    # 3. Flat-sided brass oil jug (sandwiched snugly between rear and front wooden cheeks)
    # Top plane of flat-sided brass jug (x=10..25, y=6..12)
    hline(img, 12, 23, 6, Y[0])
    put(img, 11, 7, Y[0])
    hline(img, 12, 17, 7, Y[5])
    hline(img, 18, 22, 7, Y[4])
    put(img, 23, 7, Y[3])
    put(img, 24, 7, Y[0])

    for y in range(8, 11):
        put(img, 10, y, Y[0])
        for x in range(11, 25):
            if y == 8 and x <= 16:
                c = Y[5]
            elif x <= 18:
                c = Y[4]
            elif x <= 22:
                c = Y[3]
            else:
                c = Y[2]
            put(img, x, y, c)
        put(img, 25, y, Y[0])

    # Bright front-top shoulder bevel separating top plane from flat front brass wall
    put(img, 10, 11, Y[0])
    hline(img, 11, 17, 11, Y[5])
    hline(img, 18, 22, 11, Y[4])
    hline(img, 23, 24, 11, Y[3])
    put(img, 25, 11, Y[0])

    # Flat front brass face of the jug (x=10..25, y=12..22)
    for y in range(12, 23):
        put(img, 10, y, Y[0])
        for x in range(11, 25):
            if x == 11:
                c = Y[4]
            elif x <= 15:
                c = Y[4] if y <= 13 else Y[3]
            elif x <= 20:
                c = Y[3] if y <= 14 else Y[2]
            else:
                c = Y[2] if y <= 13 else Y[1]
            put(img, x, y, c)
        put(img, 25, y, Y[0])

    # Stamped horizontal rib across the flat brass side (y=14..15)
    hline(img, 12, 16, 14, Y[5])
    hline(img, 17, 21, 14, Y[4])
    hline(img, 22, 23, 14, Y[3])
    hline(img, 12, 18, 15, Y[2])
    hline(img, 19, 23, 15, Y[1])

    # Raised round brass filler neck & stopper cap on top deck (x=17..22, y=3..7)
    hline(img, 18, 21, 3, Y[0])
    put(img, 17, 4, Y[0])
    put(img, 18, 4, Y[5])
    put(img, 19, 4, Y[5])
    put(img, 20, 4, Y[4])
    put(img, 21, 4, Y[3])
    put(img, 22, 4, Y[0])

    put(img, 17, 5, Y[0])
    put(img, 18, 5, Y[4])
    put(img, 19, 5, Y[5])
    put(img, 20, 5, Y[3])
    put(img, 21, 5, Y[2])
    put(img, 22, 5, Y[0])

    put(img, 18, 6, Y[0])
    put(img, 19, 6, Y[3])
    put(img, 20, 6, Y[2])
    put(img, 21, 6, Y[1])
    put(img, 22, 6, Y[0])

    hline(img, 19, 21, 7, Y[1])
    put(img, 22, 7, Y[2])

    # Right brass strap grip handle (x=25..28, y=7..12)
    hline(img, 25, 27, 7, Y[0])
    put(img, 25, 8, Y[4])
    put(img, 26, 8, Y[5])
    put(img, 27, 8, Y[3])
    put(img, 28, 8, Y[0])
    put(img, 27, 9, Y[3])
    put(img, 28, 9, Y[0])
    put(img, 27, 10, Y[2])
    put(img, 28, 10, Y[0])
    put(img, 26, 11, Y[2])
    put(img, 27, 11, Y[1])
    put(img, 28, 11, Y[0])
    hline(img, 25, 27, 12, Y[0])

    # Blunt pouring lip sticking well beyond the left wooden runner (x=1..10 vs runner at x=7)
    hline(img, 2, 10, 8, Y[0])  # Upper spout outline

    # Far top rim of blunt pouring channel (y=9)
    put(img, 1, 9, Y[0])
    hline(img, 2, 6, 9, Y[5])
    hline(img, 7, 10, 9, Y[4])

    # Open dark oil channel visible from 3/4 top-down + golden oil gleam at blunt tip (y=10)
    put(img, 1, 10, Y[0])
    put(img, 2, 10, Y[4])
    hline(img, 3, 7, 10, W[0])
    hline(img, 8, 10, 10, Y[3])

    # Near top rim of blunt pouring lip catching top-left light (y=11)
    put(img, 1, 11, Y[0])
    hline(img, 2, 6, 11, Y[5])
    hline(img, 7, 11, 11, Y[4])

    # Thick blunt side & underside throat of pouring lip (y=12..15)
    put(img, 1, 12, Y[0])
    hline(img, 2, 7, 12, Y[3])
    hline(img, 8, 10, 12, Y[3])

    put(img, 1, 13, Y[0])  # 5px tall blunt vertical nose (y=9..13 at x=1)
    hline(img, 2, 6, 13, Y[2])
    hline(img, 7, 10, 13, Y[2])

    hline(img, 2, 6, 14, Y[0])
    hline(img, 7, 9, 14, Y[1])
    put(img, 10, 14, Y[2])

    hline(img, 7, 10, 15, Y[0])

    # 4. Front curved wooden cheek / runner (x=7..28, y=16..28)
    front_top = {
        7: 18, 8: 17, 9: 17, 10: 18, 11: 19, 12: 19, 13: 19, 14: 18,
        15: 17, 16: 16, 17: 16, 18: 16, 19: 17, 20: 18,
        21: 19, 22: 19, 23: 19, 24: 18, 25: 17, 26: 16, 27: 16, 28: 17,
    }
    front_bot = {
        7: 21, 8: 23, 9: 24, 10: 25, 11: 26, 12: 27, 13: 27, 14: 28,
        15: 28, 16: 28, 17: 28, 18: 28, 19: 28, 20: 28, 21: 28,
        22: 27, 23: 27, 24: 26, 25: 25, 26: 24, 27: 22, 28: 20,
    }

    for x in range(7, 29):
        yt = front_top[x]
        yb = front_bot[x]
        if x in (7, 28):
            vline(img, x, yt, yb, W[0])
            continue
        put(img, x, yt, W[0])
        for y in range(yt + 1, yb):
            # 2px 3/4 top bevel plane on the wooden cheek
            if y == yt + 1:
                c = C[5] if x <= 19 else C[4]
            elif y == yt + 2:
                c = C[4] if x <= 18 else C[3]
            elif y == yb - 2:
                # Curved dark wood-grain band following the rocker arc
                c = C[2] if x <= 18 else C[1]
            elif y == yb - 1:
                c = C[2] if x <= 14 else (C[1] if x <= 22 else W[2])
            else:
                c = C[3] if x <= 18 else C[2]
            put(img, x, y, c)
        put(img, x, yb, W[0])

    # Wooden dowel pins at left and right horns
    put(img, 9, 19, C[5])
    put(img, 9, 20, W[1])
    put(img, 26, 18, C[4])
    put(img, 26, 19, W[1])

    # Central brass trunnion pivot bolt & washer on the front cheek (x=16..19, y=18..21)
    put(img, 17, 18, Y[0])
    put(img, 18, 18, Y[0])
    put(img, 16, 19, Y[0])
    put(img, 17, 19, Y[5])
    put(img, 18, 19, Y[4])
    put(img, 19, 19, Y[0])
    put(img, 16, 20, Y[0])
    put(img, 17, 20, Y[3])
    put(img, 18, 20, Y[2])
    put(img, 19, 20, Y[0])
    put(img, 17, 21, Y[0])
    put(img, 18, 21, Y[0])

    return img


def draw_mushroom_cap_shield() -> Image.Image:
    """32x32: A thick white mushroom has pushed one end of a fallen kite shield
    off the ground, exposing its scalloped orange cap under the shield rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    WH = [col("white", i) for i in range(7)]
    OR = [col("orange", i) for i in range(6)]
    CR = [col("cream", i) for i in range(7)]
    ST = [col("steel", i) for i in range(7)]
    BL = [col("blue", i) for i in range(6)]
    DW = [col("darkwood", i) for i in range(6)]
    I0 = col("ink", 0)
    A0, A1 = col("asphalt", 0), col("asphalt", 1)

    # 1. Ground contact shadow under mushroom base + cast shadow bridge to grounded shield tip
    hline(img, 5, 15, 29, I0)
    put(img, 4, 29, A1)
    put(img, 16, 29, A1)
    hline(img, 6, 14, 30, A1)

    hline(img, 16, 19, 28, A1)
    hline(img, 16, 18, 27, A0)
    hline(img, 19, 22, 27, A1)
    hline(img, 19, 22, 26, A0)
    hline(img, 23, 25, 26, A1)
    hline(img, 23, 26, 25, A0)
    hline(img, 26, 29, 25, A1)
    hline(img, 26, 30, 24, A0)

    # 2. Dark concave wooden underside sliver of the lifted shield (behind mushroom cap)
    for x in range(16, 22):
        y_under = 17 + (x - 16) // 2
        put(img, x, y_under, DW[1])
        put(img, x, y_under + 1, DW[0])

    # 3. Thick white mushroom stalk (x=5..15, y=20..29)
    stalk_spans = {
        20: (6, 14),
        21: (6, 14),
        22: (6, 14),
        23: (6, 14),
        24: (6, 14),
        25: (5, 15),
        26: (5, 15),
        27: (5, 15),
        28: (5, 15),
    }
    for y, (xl, xr) in stalk_spans.items():
        put(img, xl, y, WH[0])
        put(img, xr, y, WH[0])
        for x in range(xl + 1, xr):
            t = (x - xl) / (xr - xl)
            if y <= 22:
                c = WH[2] if t < 0.45 else WH[1]
            elif t < 0.22:
                c = WH[5] if y <= 26 else WH[4]
            elif t < 0.48:
                c = WH[6] if y <= 26 else WH[5]
            elif t < 0.68:
                c = WH[4] if y <= 27 else WH[3]
            elif t < 0.84:
                c = WH[3] if y <= 26 else WH[2]
            else:
                c = WH[2] if y <= 25 else WH[1]
            put(img, x, y, c)
    hline(img, 6, 14, 29, WH[0])
    # Subtle organic stem fiber accents
    put(img, 9, 26, WH[4])
    put(img, 11, 24, WH[3])

    # 4. Scalloped orange mushroom cap exposed under the lifted shield rim (x=3..18)
    # 4 distinct rounded scalloped lobes at x=(4..5), (8..9), (12..13), (15..16)
    cap_bot = {
        3: 19,
        4: 21, 5: 21,
        6: 20,          # Scallop notch 1
        7: 21, 8: 22, 9: 22,
        10: 21,         # Scallop notch 2
        11: 21, 12: 22, 13: 22,
        14: 20,         # Scallop notch 3
        15: 21, 16: 21, 17: 20,
        18: 19,
    }
    # Cream gill peeks tucked in the scallop notches + scalloped cast shadow on white stalk
    put(img, 6, 21, CR[2])
    put(img, 10, 22, CR[3])
    put(img, 14, 21, CR[2])
    for x in range(7, 14):
        sy = cap_bot[x] + 1
        if sy <= 24:
            put(img, x, sy, WH[1] if x >= 10 else WH[2])

    for x, yb in cap_bot.items():
        yt = 12
        if x in (3, 18):
            vline(img, x, yt, yb, OR[0])
            continue
        for y in range(yt, yb):
            # Scallop vertical crease ribs above notches (x=6, 10, 14)
            if x == 6 and y >= 16:
                c = OR[2]
            elif x == 10 and y >= 17:
                c = OR[2]
            elif x == 14 and y >= 17:
                c = OR[1]
            elif x <= 5:
                c = OR[5] if y in (16, 17) and x == 4 else (OR[4] if y >= 18 else OR[3])
            elif x <= 9:
                if x in (7, 8) and y in (17, 18):
                    c = OR[5]
                elif y == yb - 1:
                    c = OR[4]
                else:
                    c = OR[4] if x <= 8 else OR[3]
            elif x <= 13:
                if x == 12 and y in (18, 19):
                    c = OR[4]
                elif y == yb - 1:
                    c = OR[3]
                else:
                    c = OR[3] if x <= 12 else OR[2]
            else:
                c = OR[3] if (x == 15 and y >= 19) else OR[2]
            put(img, x, y, c)
        put(img, x, yb, OR[0])

    # 5. Fallen kite shield tilted up at top-left by the mushroom, pointed tip grounded at (29, 22..24)
    p0x, p0y = 6.8, 7.0
    p1x, p1y = 29.0, 22.0
    dx_a, dy_a = p1x - p0x, p1y - p0y
    axis_len = math.hypot(dx_a, dy_a)
    ux, uy = dx_a / axis_len, dy_a / axis_len
    vx, vy = -uy, ux  # Points down-left toward the viewer's lifted front rim

    hw_max = 5.8
    crown_len = 4.3

    def shield_hw(u: float) -> float:
        if u < -crown_len or u > axis_len + 0.3:
            return -1.0
        if u < 0.0:
            return hw_max * math.sqrt(max(0.0, 1.0 - (u / crown_len) ** 2))
        t = min(1.0, u / axis_len)
        return hw_max * ((1.0 - t) ** 0.78)

    top_mask = [[False] * 32 for _ in range(32)]
    uv_grid = [[(0.0, 0.0, -1.0)] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            rx, ry = x - p0x, y - p0y
            u = rx * ux + ry * uy
            v = rx * vx + ry * vy
            hw = shield_hw(u)
            uv_grid[y][x] = (u, v, hw)
            if hw >= 0.0 and abs(v) <= hw:
                top_mask[y][x] = True

    # 2px vertical front steel rim face along the near/lower edge of the tilted kite shield
    rim_face = [[False] * 32 for _ in range(32)]
    for y in range(1, 32):
        for x in range(32):
            if not top_mask[y][x]:
                for dy_up in (1, 2):
                    if y - dy_up >= 0 and top_mask[y - dy_up][x]:
                        u_up, v_up, _ = uv_grid[y - dy_up][x]
                        if v_up >= -0.4 or u_up >= axis_len - 1.5:
                            rim_face[y][x] = True
                            break

    shield_mask = [[top_mask[y][x] or rim_face[y][x] for x in range(32)] for y in range(32)]

    for y in range(32):
        for x in range(32):
            if not shield_mask[y][x]:
                continue

            # Watertight 1px outer outline in steel[0]
            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32) or not shield_mask[ny][nx]:
                    is_outer = True
                    break
            if is_outer:
                put(img, x, y, ST[0])
                continue

            if rim_face[y][x]:
                # Vertical front thickness of the steel shield rim
                c = ST[2] if (y - 1 >= 0 and top_mask[y - 1][x] and x < 21) else ST[1]
                put(img, x, y, c)
                continue

            # Top plane of the fallen kite shield
            u, v, hw = uv_grid[y][x]
            edge_dist = min(hw - abs(v), u + crown_len, (axis_len + 0.3 - u) * 0.55)

            if edge_dist < 1.35:
                # Raised steel border rim around top face
                if v > 0.0:
                    c = ST[5] if x < 16 else (ST[4] if x < 24 else ST[3])
                elif u < 3.5:
                    c = ST[6] if x < 10 else ST[5]
                else:
                    c = ST[4] if x < 21 else ST[3]
                put(img, x, y, c)
            elif abs(u - 3.2) ** 2 + v ** 2 <= 2.7:
                # Raised central steel umbo/boss
                c = ST[6] if (u < 3.2 and v < 0.2) else (ST[4] if v < 0.6 else ST[2])
                put(img, x, y, c)
            elif (abs(v) <= 0.65 and -1.6 <= u <= axis_len - 3.2) or (
                abs(u - 3.2) <= 0.72 and abs(v) <= 3.6
            ):
                # Steel spine & heraldic cross-arm along shield centerline
                c = ST[5] if (v < 0.0 and u < 14.0) else (ST[4] if v <= 0.35 else ST[2])
                put(img, x, y, c)
            elif edge_dist < 2.05:
                # Inner dark blue groove inside steel border
                put(img, x, y, BL[0])
            else:
                # Convex painted blue kite-shield field lit from top-left
                light = (-0.55 * (u / axis_len)) - (0.45 * (v / max(1.0, hw)))
                if u < 3.0 and v < -0.5 and light > -0.1:
                    c = BL[5]
                elif light > -0.18:
                    c = BL[4]
                elif light > -0.36:
                    c = BL[3]
                elif light > -0.55:
                    c = BL[2]
                else:
                    c = BL[1]
                put(img, x, y, c)

    # Rivet highlights along the lifted steel rim
    for rx, ry in ((5, 12), (10, 14), (16, 17), (22, 19)):
        if shield_mask[ry][rx]:
            put(img, rx, ry, ST[6])

    # Crisp contact shadow cast by the lifted shield rim onto the top of the orange mushroom cap
    for x in range(4, 18):
        for y in range(11, 20):
            if shield_mask[y][x] and y + 1 < 32 and not shield_mask[y + 1][x]:
                if y + 1 < cap_bot.get(x, -1):
                    put(img, x, y + 1, OR[0])
                if y + 2 < cap_bot.get(x, -1):
                    put(img, x, y + 2, OR[1])
                break

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-porters-wedge-lunchbox", (32, 16), draw_porters_wedge_lunchbox()),
        ("fa-lamp-oil-rocker", (32, 32), draw_lamp_oil_rocker()),
        ("fa-mushroom-cap-shield", (32, 32), draw_mushroom_cap_shield()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()