import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in colors] for name, colors in PALETTE_RAW.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for colors in PAL.values() for c in colors
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_turning_bootjack() -> Image.Image:
    """32x16 px: Broad oak bootjack resting at a shallow angle on a chunky crossfoot,
    deep U-shaped heel notch at its raised left end, ridged heel plate across the low right front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["wood"]
    S = PAL["steel"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the floor plane
    hline(img, 5, 9, 13, SH[2])
    hline(img, 8, 9, 12, SH[1])
    hline(img, 9, 16, 14, SH[1])
    hline(img, 10, 15, 14, SH[0])
    hline(img, 16, 20, 13, SH[0])
    hline(img, 16, 20, 14, SH[2])
    hline(img, 20, 30, 14, SH[0])
    px(img, 20, 14, SH[1])
    px(img, 30, 14, SH[1])
    vline(img, 30, 12, 13, SH[2])

    # 2. Rear lug of the chunky transverse crossfoot peeking behind the back edge
    hline(img, 11, 14, 0, W[0])
    px(img, 10, 1, W[0])
    hline(img, 11, 13, 1, W[5])
    px(img, 13, 1, W[4])
    px(img, 14, 1, W[0])

    # 3. Raised left end (x=2..9) with deep U-shaped heel notch and visible inner wall thickness
    # Rounded horn tips at x=2
    px(img, 2, 2, W[0])
    px(img, 2, 3, W[5])
    px(img, 2, 4, W[2])
    px(img, 2, 5, W[0])

    px(img, 2, 8, W[0])
    px(img, 2, 9, W[5])
    px(img, 2, 10, W[2])
    px(img, 2, 11, W[0])

    # Upper and lower horns framing the open U-notch (x=3..6, open transparent channel at y=6)
    for x in range(3, 7):
        # Upper horn: top plane (y=2..3) + vertical inner wall (y=4) + bottom outline (y=5)
        px(img, x, 1, W[0])
        px(img, x, 2, W[6])
        px(img, x, 3, W[5])
        px(img, x, 4, W[2])
        px(img, x, 5, W[0])
        # Lower horn: top plane (y=8..9) + vertical front face (y=10) + bottom outline (y=11)
        px(img, x, 7, W[0])
        px(img, x, 8, W[6] if x <= 4 else W[5])
        px(img, x, 9, W[4])
        px(img, x, 10, W[2])
        px(img, x, 11, W[0])

    # Rounded inner U-crotch (x=7..9) transitioning smoothly into the broad oak plank
    # x=7
    px(img, 7, 1, W[0])
    px(img, 7, 2, W[6])
    px(img, 7, 3, W[5])
    px(img, 7, 4, W[4])
    px(img, 7, 5, W[2])
    px(img, 7, 6, W[0])
    px(img, 7, 7, W[6])
    px(img, 7, 8, W[5])
    px(img, 7, 9, W[4])
    px(img, 7, 10, W[2])
    px(img, 7, 11, W[0])

    # x=8
    px(img, 8, 1, W[0])
    px(img, 8, 2, W[6])
    px(img, 8, 3, W[5])
    px(img, 8, 4, W[5])
    px(img, 8, 5, W[3])
    px(img, 8, 6, W[2])
    px(img, 8, 7, W[6])
    px(img, 8, 8, W[5])
    px(img, 8, 9, W[4])
    px(img, 8, 10, W[2])
    px(img, 8, 11, W[0])

    # x=9 (bright top-left light catching the inner right rim of the U-crotch)
    px(img, 9, 1, W[0])
    px(img, 9, 2, W[6])
    vline(img, 9, 3, 5, W[5])
    px(img, 9, 6, W[6])
    vline(img, 9, 7, 8, W[5])
    px(img, 9, 9, W[4])
    px(img, 9, 10, W[2])
    px(img, 9, 11, W[0])

    # 4. Broad oak plank sloping at a shallow incline from crossfoot (x=10..14) to mid-span (x=15..19)
    for x in range(10, 15):
        px(img, x, 2, W[0])
        px(img, x, 3, W[6])
        vline(img, x, 4, 7, W[5])
        px(img, x, 8, W[4])
        px(img, x, 9, W[3])
    # Subtle oak wood grain streaks
    px(img, 11, 5, W[4])
    px(img, 12, 5, W[4])
    px(img, 13, 6, W[4])
    px(img, 11, 7, W[6])

    # Mid-span plank section (x=15..19) sloping down toward the low front
    for x in range(15, 20):
        px(img, x, 3, W[0])
        px(img, x, 4, W[6])
        vline(img, x, 5, 8, W[5])
        px(img, x, 9, W[4])
        px(img, x, 10, W[3])
        px(img, x, 11, W[2])
        px(img, x, 12, W[0])
    px(img, 16, 6, W[4])
    px(img, 17, 6, W[4])
    px(img, 18, 7, W[4])
    px(img, 15, 5, W[6])
    px(img, 16, 5, W[6])

    # 5. Chunky crossfoot projecting proud in front and supporting the inclined plank (x=10..15, y=9..13)
    vline(img, 10, 9, 13, W[0])
    hline(img, 11, 14, 9, W[0])
    hline(img, 11, 13, 10, W[6])  # Lit top ledge of projecting crossfoot end
    hline(img, 11, 13, 11, W[4])  # Chunky end-grain front face
    hline(img, 11, 13, 12, W[3])
    px(img, 12, 11, W[5])
    px(img, 14, 10, W[2])         # Shaded right side face of the crossfoot block
    vline(img, 14, 11, 12, W[1])
    hline(img, 11, 14, 13, W[0])
    vline(img, 15, 10, 13, W[0])

    # 6. Ridged steel heel plate across the low front (x=20..28, y=4..13)
    vline(img, 20, 4, 12, S[0])
    px(img, 20, 13, S[0])
    hline(img, 20, 28, 4, S[0])
    vline(img, 28, 4, 13, S[0])
    hline(img, 20, 28, 13, S[0])

    for x in range(21, 28):
        is_ridge = (x % 2 == 1)  # Ridges at x=21, 23, 25, 27; grooves at x=22, 24, 26
        if is_ridge:
            px(img, x, 5, S[6])
            vline(img, x, 6, 9, S[5])
            px(img, x, 10, S[4])
            px(img, x, 11, S[4])  # Front wrap ridge lip
            px(img, x, 12, S[3])
        else:
            px(img, x, 5, S[3])
            vline(img, x, 6, 10, S[2])
            px(img, x, 11, S[2])  # Front wrap groove
            px(img, x, 12, S[1])

    # Mounting screw glints at plate corners
    px(img, 21, 5, S[6])
    px(img, 21, 10, S[6])
    px(img, 27, 5, S[6])
    px(img, 27, 10, S[5])

    # 7. Low front oak nose lip beyond the heel plate (x=29..30)
    px(img, 29, 5, W[0])
    px(img, 29, 6, W[6])
    vline(img, 29, 7, 9, W[5])
    px(img, 29, 10, W[4])
    vline(img, 29, 11, 12, W[2])
    px(img, 29, 13, W[0])
    vline(img, 30, 6, 12, W[0])

    return img


def draw_proud_red_binding(img: Image.Image, x0: int, y_top: int, side_buckle_right: bool) -> None:
    """Draws a chunky 3/4 top-down red leather ski binding standing proud of an 8px-wide ski shaft."""
    A = PAL["cream"]
    R = PAL["red"]
    S = PAL["steel"]

    # Cast shadow falling downward-right onto the pale ash front face below the binding
    hline(img, x0 + 1, x0 + 5, y_top + 9, A[1])
    hline(img, x0 + 2, x0 + 5, y_top + 10, A[2])
    hline(img, x0 + 3, x0 + 5, y_top + 11, A[3])

    # Top outline against ski face
    hline(img, x0 + 1, x0 + 6, y_top, R[0])

    # Top plane of the thick arched red leather boot strap standing proud toward viewer
    px(img, x0, y_top + 1, R[0])
    px(img, x0 + 1, y_top + 1, R[5])
    hline(img, x0 + 2, x0 + 5, y_top + 1, R[4])
    px(img, x0 + 6, y_top + 1, R[3])
    px(img, x0 + 7, y_top + 1, R[0])

    # Hollow dark boot-toe opening visible from 3/4 above inside the proud leather loop
    px(img, x0 - 1, y_top + 2, R[0])
    px(img, x0, y_top + 2, R[5])
    px(img, x0 + 1, y_top + 2, R[4])
    px(img, x0 + 2, y_top + 2, R[0])
    px(img, x0 + 3, y_top + 2, R[1])
    px(img, x0 + 4, y_top + 2, R[0])
    px(img, x0 + 5, y_top + 2, R[4])
    px(img, x0 + 6, y_top + 2, R[3])
    px(img, x0 + 7, y_top + 2, R[2])
    px(img, x0 + 8, y_top + 2, R[0])

    # Thick front-top roll of the proud red leather arch (projects 1px wider on each side)
    px(img, x0 - 1, y_top + 3, R[0])
    px(img, x0, y_top + 3, R[4])
    px(img, x0 + 1, y_top + 3, R[5])
    hline(img, x0 + 2, x0 + 4, y_top + 3, R[4])
    px(img, x0 + 5, y_top + 3, R[3])
    px(img, x0 + 6, y_top + 3, R[2])
    px(img, x0 + 7, y_top + 3, R[1])
    px(img, x0 + 8, y_top + 3, R[0])

    # Broad sculpted front leather cuff face (y_top+4 .. y_top+5)
    for dy in (4, 5):
        px(img, x0 - 1, y_top + dy, R[0])
        px(img, x0, y_top + dy, R[3])
        px(img, x0 + 1, y_top + dy, R[4] if dy == 4 else R[3])
        px(img, x0 + 2, y_top + dy, R[4] if dy == 4 else R[3])
        px(img, x0 + 3, y_top + dy, R[3])
        px(img, x0 + 4, y_top + dy, R[2])
        px(img, x0 + 5, y_top + dy, R[2] if dy == 4 else R[1])
        px(img, x0 + 6, y_top + dy, R[1])
        px(img, x0 + 7, y_top + dy, R[1])
        px(img, x0 + 8, y_top + dy, R[0])

    # Bottom outline of proud toe arch
    hline(img, x0, x0 + 7, y_top + 6, R[0])

    # Lower red leather heel-cable strap & baseplate (y_top+7 .. y_top+8)
    px(img, x0, y_top + 7, R[0])
    px(img, x0 + 1, y_top + 7, R[4])
    px(img, x0 + 2, y_top + 7, R[3])
    px(img, x0 + 3, y_top + 7, R[3])
    px(img, x0 + 4, y_top + 7, R[2])
    px(img, x0 + 5, y_top + 7, R[2])
    px(img, x0 + 6, y_top + 7, R[1])
    px(img, x0 + 7, y_top + 7, R[0])
    hline(img, x0 + 1, x0 + 6, y_top + 8, R[0])

    # Outlined steel side buckle & center pin latch (strictly outlined with steel[0])
    bx = (x0 + 6) if side_buckle_right else (x0 - 1)
    fill_rect(img, bx, y_top + 4, bx + 2, y_top + 6, S[0])
    px(img, bx + 1, y_top + 4, S[6])
    px(img, bx + 1, y_top + 5, S[4])

    # Center steel toe-clamp buckle on lower strap
    fill_rect(img, x0 + 2, y_top + 6, x0 + 5, y_top + 8, S[0])
    px(img, x0 + 3, y_top + 7, S[6])
    px(img, x0 + 4, y_top + 7, S[4])


def draw_crooked_ski_pair() -> Image.Image:
    """32x48 px: Two long ash skis leaning against the wall on flat tails,
    with widely splayed upturned tips and thick red leather bindings standing proud."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    A = PAL["cream"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the two flat tails on the floor
    # Left tail shadow (tail rests at y=43, x=8..15)
    hline(img, 7, 16, 44, SH[1])
    hline(img, 8, 15, 44, SH[0])
    hline(img, 8, 16, 45, SH[2])
    px(img, 16, 43, SH[2])

    # Right tail shadow (tail rests 1px lower/crooked at y=44, x=17..24)
    hline(img, 16, 25, 45, SH[1])
    hline(img, 17, 24, 45, SH[0])
    hline(img, 17, 25, 46, SH[2])
    px(img, 25, 44, SH[2])

    # 2. Left ash ski shaft (y=10..43), leaning & splaying widely outward to top-left
    for y in range(10, 44):
        x0 = int(round(2.0 + (y - 10) * (6.0 / 33.0)))
        if y == 43:
            # Flat squared tail edge on floor
            hline(img, x0, x0 + 7, y, A[0])
        elif y == 42:
            # Forward-leaning flat tail top chamfer
            px(img, x0, y, A[0])
            hline(img, x0 + 1, x0 + 4, y, A[5])
            px(img, x0 + 5, y, A[4])
            px(img, x0 + 6, y, A[1])
            px(img, x0 + 7, y, A[0])
        else:
            px(img, x0, y, A[0])
            # Pale ash front face with top-left highlight, center fuller groove, and right 3D wood edge
            if y in (10, 11):
                # Subtle horizontal curve shadow where the shovel bends forward away from wall
                px(img, x0 + 1, y, A[4])
                px(img, x0 + 2, y, A[3])
                px(img, x0 + 3, y, A[2])
                px(img, x0 + 4, y, A[3])
                px(img, x0 + 5, y, A[2])
            else:
                px(img, x0 + 1, y, A[5] if y < 37 else A[4])
                px(img, x0 + 2, y, A[4])
                px(img, x0 + 3, y, A[3] if y < 40 else A[4])  # Traditional vertical fuller groove
                px(img, x0 + 4, y, A[4])
                px(img, x0 + 5, y, A[3])
            px(img, x0 + 6, y, A[1])  # Shaded 3D right side-thickness of the ash plank
            px(img, x0 + 7, y, A[0])

    # Left ski upturned forward-curled shovel tip (y=2..9, x=2..9)
    left_tip_rows = {
        9: (2, [A[0], A[6], A[5], A[5], A[4], A[3], A[1], A[0]]),
        8: (2, [A[0], A[6], A[6], A[5], A[5], A[3], A[1], A[0]]),
        7: (2, [A[0], A[6], A[6], A[5], A[4], A[2], A[1], A[0]]),
        6: (2, [A[0], A[6], A[5], A[4], A[2], A[1], A[0]]),
        5: (3, [A[0], A[6], A[5], A[3], A[1], A[0]]),
        4: (3, [A[0], A[6], A[4], A[2], A[0]]),
        3: (4, [A[0], A[6], A[1], A[0]]),
        2: (4, [A[0], A[0]]),
    }
    for y, (sx, cols) in left_tip_rows.items():
        for i, col in enumerate(cols):
            px(img, sx + i, y, col)

    # 3. Right ash ski shaft (y=12..44), splaying crookedly & widely outward to top-right
    for y in range(12, 45):
        x0 = int(round(23.0 - (y - 12) * (6.0 / 32.0)))
        if y == 44:
            # Flat squared tail edge on floor
            hline(img, x0, x0 + 7, y, A[0])
        elif y == 43:
            # Forward-leaning flat tail top chamfer
            px(img, x0, y, A[0])
            hline(img, x0 + 1, x0 + 4, y, A[5])
            px(img, x0 + 5, y, A[3])
            px(img, x0 + 6, y, A[1])
            px(img, x0 + 7, y, A[0])
        else:
            px(img, x0, y, A[0])
            if y in (12, 13):
                # Bend throat shadow below forward-upturned shovel
                px(img, x0 + 1, y, A[4])
                px(img, x0 + 2, y, A[3])
                px(img, x0 + 3, y, A[2])
                px(img, x0 + 4, y, A[3])
                px(img, x0 + 5, y, A[2])
            else:
                px(img, x0 + 1, y, A[5] if y < 38 else A[4])
                px(img, x0 + 2, y, A[4])
                px(img, x0 + 3, y, A[3] if y < 41 else A[4])  # Fuller groove
                px(img, x0 + 4, y, A[4])
                px(img, x0 + 5, y, A[3])
            px(img, x0 + 6, y, A[1])  # Shaded 3D right side-thickness
            px(img, x0 + 7, y, A[0])

    # Right ski upturned forward-curled shovel tip (y=4..11, x=23..30)
    right_tip_rows = {
        11: (23, [A[0], A[6], A[5], A[5], A[4], A[3], A[1], A[0]]),
        10: (23, [A[0], A[6], A[6], A[5], A[5], A[3], A[1], A[0]]),
        9: (23, [A[0], A[6], A[6], A[5], A[4], A[2], A[1], A[0]]),
        8: (24, [A[0], A[6], A[5], A[4], A[2], A[1], A[0]]),
        7: (24, [A[0], A[6], A[5], A[3], A[1], A[0]]),
        6: (25, [A[0], A[6], A[4], A[2], A[0]]),
        5: (26, [A[0], A[6], A[1], A[0]]),
        4: (27, [A[0], A[0]]),
    }
    for y, (sx, cols) in right_tip_rows.items():
        for i, col in enumerate(cols):
            px(img, sx + i, y, col)

    # 4. Thick red leather bindings standing proud of both pale ash front faces
    draw_proud_red_binding(img, x0=5, y_top=21, side_buckle_right=False)
    draw_proud_red_binding(img, x0=20, y_top=23, side_buckle_right=True)

    return img


def draw_lodge_rocker() -> Image.Image:
    """32x48 px: High slatted pine rocker with square moss-green seat pad,
    thick open arms, and two long curved runners projecting beyond the front legs."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    P = PAL["cha"]
    M = PAL["moss"]
    SH = PAL["asphalt"]

    # 1. Soft opaque floor contact shadow under both curved runners and chair belly
    # Left runner shadow track
    hline(img, 6, 9, 39, SH[2])
    hline(img, 5, 8, 40, SH[1])
    hline(img, 4, 7, 41, SH[1])
    hline(img, 3, 7, 42, SH[0])
    hline(img, 2, 6, 44, SH[1])
    hline(img, 1, 6, 45, SH[1])
    hline(img, 2, 5, 45, SH[0])
    hline(img, 1, 5, 46, SH[2])
    hline(img, 2, 4, 46, SH[1])

    # Right runner shadow track
    hline(img, 22, 25, 39, SH[2])
    hline(img, 23, 26, 40, SH[1])
    hline(img, 24, 27, 41, SH[1])
    hline(img, 24, 28, 42, SH[0])
    hline(img, 25, 29, 44, SH[1])
    hline(img, 25, 30, 45, SH[1])
    hline(img, 26, 29, 45, SH[0])
    hline(img, 26, 30, 46, SH[2])
    hline(img, 27, 29, 46, SH[1])

    # Soft ambient shadow on floor between runners
    hline(img, 9, 22, 40, SH[2])
    hline(img, 10, 21, 41, SH[2])
    hline(img, 12, 19, 41, SH[1])

    # 2. Rear runner tails & shaded rear legs under the seat
    # Left rear runner tail curving up slightly at back (x=6..9, y=36..40)
    hline(img, 7, 9, 36, P[0])
    px(img, 7, 37, P[0])
    px(img, 8, 37, P[4])
    px(img, 9, 37, P[0])
    px(img, 6, 38, P[0])
    px(img, 7, 38, P[4])
    px(img, 8, 38, P[2])
    px(img, 9, 38, P[0])
    px(img, 6, 39, P[3])
    px(img, 7, 39, P[2])
    px(img, 8, 39, P[0])

    # Right rear runner tail curving up slightly at back (x=22..25, y=36..40)
    hline(img, 22, 24, 36, P[0])
    px(img, 22, 37, P[0])
    px(img, 23, 37, P[3])
    px(img, 24, 37, P[0])
    px(img, 22, 38, P[0])
    px(img, 23, 38, P[3])
    px(img, 24, 38, P[2])
    px(img, 25, 38, P[0])
    px(img, 23, 39, P[0])
    px(img, 24, 39, P[2])
    px(img, 25, 39, P[3])

    # Shaded rear legs (y=35..37)
    for y in range(35, 38):
        px(img, 7, y, P[0])
        px(img, 8, y, P[3])
        px(img, 9, y, P[0])
        px(img, 22, y, P[0])
        px(img, 23, y, P[2])
        px(img, 24, y, P[0])

    # 3. High slatted pine backrest (x=6..25, y=2..21)
    # Outer vertical back stiles/posts (x=6..8 and x=23..25)
    hline(img, 6, 8, 2, P[0])
    px(img, 6, 3, P[0])
    px(img, 7, 3, P[7])  # Post finial top plane
    px(img, 8, 3, P[0])
    for y in range(4, 22):
        px(img, 6, y, P[0])
        px(img, 7, y, P[6] if y < 15 else P[5])
        px(img, 8, y, P[0])

    hline(img, 23, 25, 2, P[0])
    px(img, 23, 3, P[0])
    px(img, 24, 3, P[6])  # Post finial top plane
    px(img, 25, 3, P[0])
    for y in range(4, 22):
        px(img, 23, y, P[0])
        px(img, 24, y, P[5] if y < 15 else P[4])
        px(img, 25, y, P[0])

    # Thick arched pine crest rail (x=8..23, y=2..7) with visible 2px top plane
    hline(img, 9, 22, 2, P[0])
    hline(img, 9, 17, 3, P[7])   # Lit top plane of crest rail
    hline(img, 18, 22, 3, P[6])
    hline(img, 8, 16, 4, P[6])   # Front-top bevel joining posts seamlessly
    hline(img, 17, 23, 4, P[5])
    hline(img, 8, 17, 5, P[5])   # Pine front face
    hline(img, 18, 23, 5, P[4])
    hline(img, 8, 15, 6, P[5])
    hline(img, 16, 23, 6, P[4])
    px(img, 11, 5, P[6])         # Subtle pine grain highlight
    px(img, 12, 5, P[6])
    px(img, 20, 6, P[3])
    px(img, 21, 6, P[3])
    hline(img, 9, 22, 7, P[0])

    # Vertical pine slats (y=8..18) separated by transparent alpha=0 gaps at x=9, 13, 18, 22
    for y in range(8, 19):
        # Left slat (x=10..12)
        px(img, 10, y, P[0])
        px(img, 11, y, P[6] if y < 14 else P[5])
        px(img, 12, y, P[0])
        # Wide center lodge splat (x=14..17)
        px(img, 14, y, P[0])
        px(img, 15, y, P[6] if y < 15 else P[5])
        px(img, 16, y, P[5] if y < 13 else P[4])
        px(img, 17, y, P[0])
        # Right slat (x=19..21)
        px(img, 19, y, P[0])
        px(img, 20, y, P[5] if y < 13 else P[4])
        px(img, 21, y, P[0])

    # Lower horizontal backrest rail (x=8..23, y=19..20)
    hline(img, 9, 22, 19, P[0])
    hline(img, 8, 16, 20, P[6])
    hline(img, 17, 23, 20, P[5])

    # 4. Square moss-green seat pad (x=7..24, y=21..32) — large visible 3/4 top plane + plump front face
    hline(img, 8, 23, 21, M[0])
    vline(img, 7, 22, 31, M[0])
    vline(img, 24, 22, 31, M[0])
    hline(img, 7, 24, 32, M[0])

    # Top plane of square moss-green cushion (y=22..29)
    fill_rect(img, 8, 22, 23, 29, M[4])
    # Top-left crown highlight
    fill_rect(img, 9, 22, 17, 25, M[5])
    hline(img, 9, 14, 26, M[5])
    # Soft rear & right edge shading
    hline(img, 8, 23, 22, M[3])
    hline(img, 9, 15, 22, M[4])
    fill_rect(img, 21, 23, 23, 29, M[3])
    # Front-top cushion roll highlight
    hline(img, 9, 18, 29, M[5])
    hline(img, 19, 21, 29, M[4])

    # 4 tufted cushion dimples on the square pad
    for tx, ty in ((12, 24), (19, 24), (12, 27), (19, 27)):
        px(img, tx, ty, M[2])
        px(img, tx, ty + 1, M[5] if tx == 12 else M[4])

    # Plump front thickness of the moss-green seat pad (y=30..31)
    hline(img, 8, 17, 30, M[3])
    hline(img, 18, 23, 30, M[2])
    hline(img, 8, 14, 31, M[2])
    hline(img, 15, 23, 31, M[1])

    # 5. Pine seat deck & front apron supporting pad and arm posts (x=2..29, y=32..34)
    # Visible side ledges under the open arms
    px(img, 2, 32, P[0])
    hline(img, 3, 6, 32, P[6])
    hline(img, 25, 28, 32, P[5])
    px(img, 29, 32, P[0])

    # Continuous front pine seat rail
    px(img, 2, 33, P[0])
    hline(img, 3, 16, 33, P[5])
    hline(img, 17, 28, 33, P[4])
    px(img, 29, 33, P[0])
    hline(img, 3, 28, 34, P[0])

    # 6. Thick open arms (x=1..5 left, x=26..30 right) leaving open alpha=0 windows at x=5..6 & x=25..26 (y=26..31)
    # Left front arm spindle post (x=2..4, y=27..32)
    for y in range(27, 33):
        px(img, 2, y, P[0])
        px(img, 3, y, P[6] if y < 30 else P[5])
        px(img, 4, y, P[0])

    # Right front arm spindle post (x=27..29, y=27..32)
    for y in range(27, 33):
        px(img, 27, y, P[0])
        px(img, 28, y, P[5] if y < 30 else P[4])
        px(img, 29, y, P[0])

    # Left thick paddle armrest (y=17..26): broad top plane + chunky overhanging front knuckle
    hline(img, 4, 6, 17, P[0])
    px(img, 3, 18, P[0])
    hline(img, 4, 5, 18, P[7])
    px(img, 6, 18, P[6])
    px(img, 2, 19, P[0])
    hline(img, 3, 4, 19, P[7])
    px(img, 5, 19, P[6])
    px(img, 6, 19, P[0])
    for y in range(20, 25):
        px(img, 1, y, P[0])
        px(img, 2, y, P[7])
        px(img, 3, y, P[7] if y == 24 else P[6])
        px(img, 4, y, P[6] if y == 24 else P[5])
        px(img, 5, y, P[0])
    # Thick front vertical face of left armrest
    px(img, 1, 25, P[0])
    px(img, 2, 25, P[5])
    px(img, 3, 25, P[4])
    px(img, 4, 25, P[3])
    px(img, 5, 25, P[0])
    hline(img, 1, 5, 26, P[0])

    # Right thick paddle armrest (y=17..26)
    hline(img, 25, 27, 17, P[0])
    px(img, 25, 18, P[5])
    hline(img, 26, 27, 18, P[6])
    px(img, 28, 18, P[0])
    px(img, 25, 19, P[0])
    px(img, 26, 19, P[6])
    hline(img, 27, 28, 19, P[5])
    px(img, 29, 19, P[0])
    for y in range(20, 25):
        px(img, 26, y, P[0])
        px(img, 27, y, P[6])
        px(img, 28, y, P[6] if y == 24 else P[5])
        px(img, 29, y, P[5] if y == 24 else P[4])
        px(img, 30, y, P[0])
    # Thick front vertical face of right armrest
    px(img, 26, 25, P[0])
    px(img, 27, 25, P[4])
    px(img, 28, 25, P[3])
    px(img, 29, 25, P[2])
    px(img, 30, 25, P[0])
    hline(img, 26, 30, 26, P[0])

    # 7. Front stretcher rung & front legs (ending on top of the runners at y=40)
    hline(img, 6, 25, 37, P[0])
    hline(img, 6, 16, 38, P[5])
    hline(img, 17, 25, 38, P[4])
    hline(img, 6, 25, 39, P[0])

    for y in range(35, 41):
        # Left front leg (x=3..6)
        px(img, 3, y, P[0])
        px(img, 4, y, P[6])
        px(img, 5, y, P[4])
        px(img, 6, y, P[0])
        # Right front leg (x=25..28)
        px(img, 25, y, P[0])
        px(img, 26, y, P[5])
        px(img, 27, y, P[3])
        px(img, 28, y, P[0])

    # 8. Two long curved pine runners projecting 5px forward beyond the front legs (y=41..45)
    # Left curved runner horn (sweeps forward from x=3..6 under front leg & curls upward at x=1..2)
    left_runner = {
        41: (3, [P[0], P[7], P[5], P[0]]),
        42: (1, [P[0], P[0], P[7], P[6], P[3], P[0]]),
        43: (1, [P[0], P[7], P[7], P[5], P[3], P[0]]),
        44: (2, [P[0], P[4], P[3], P[0]]),
        45: (3, [P[0], P[0], P[0]]),
    }
    for y, (sx, cols) in left_runner.items():
        for i, col in enumerate(cols):
            px(img, sx + i, y, col)

    # Right curved runner horn (sweeps forward from x=25..28 under front leg & curls upward at x=29..30)
    right_runner = {
        41: (25, [P[0], P[6], P[4], P[0]]),
        42: (25, [P[0], P[4], P[6], P[6], P[0], P[0]]),
        43: (25, [P[0], P[3], P[5], P[6], P[6], P[0]]),
        44: (26, [P[0], P[3], P[2], P[0]]),
        45: (26, [P[0], P[0], P[0]]),
    }
    for y, (sx, cols) in right_runner.items():
        for i, col in enumerate(cols):
            px(img, sx + i, y, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid semi-transparent alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-turning-bootjack", (32, 16), draw_turning_bootjack()),
        ("fa-crooked-ski-pair", (32, 48), draw_crooked_ski_pair()),
        ("fa-lodge-rocker", (32, 48), draw_lodge_rocker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()