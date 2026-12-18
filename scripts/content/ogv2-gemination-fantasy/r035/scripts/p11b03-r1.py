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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_cloth_torch_head(img: Image.Image, x0: int, y0: int, tie_left: bool = True) -> None:
    """Draws a 6x5 fat cloth-wrapped unlit torch head in 3/4 top-down view at (x0..x0+5, y0..y0+4)."""
    cr = PAL["cream"]
    asp = PAL["asphalt"]
    soil = PAL["soil"]

    # Top and bottom outlines of the bulbous cloth wrap
    hspan(img, x0 + 1, x0 + 4, y0, cr[0])
    hspan(img, x0 + 1, x0 + 4, y0 + 4, cr[0])

    # Top lit plane of cloth wrap (y0 + 1) with diagonal bandage folds
    top_row = [cr[5], cr[6], cr[4], cr[5]]
    for i, c in enumerate(top_row):
        put(img, x0 + 1 + i, y0 + 1, c)
    put(img, x0 + 5, y0 + 1, cr[0])

    # Middle rounded front of cloth wrap (y0 + 2) with crisscross cloth texture & subtle unlit pitch smudge
    mid_row = [cr[4], cr[3], cr[5], cr[3]]
    for i, c in enumerate(mid_row):
        put(img, x0 + 1 + i, y0 + 2, c)
    put(img, x0 + 5, y0 + 2, cr[2])
    put(img, x0 + 4, y0 + 2, soil[2])  # small dry pitch/resin fleck on unlit cloth

    # Lower shaded front of cloth wrap (y0 + 3)
    bot_row = [cr[2], cr[1], cr[2], cr[1]]
    for i, c in enumerate(bot_row):
        put(img, x0 + 1 + i, y0 + 3, c)
    put(img, x0 + 5, y0 + 3, cr[0])

    # Cord/tar binding clamping cloth to wooden shaft at x0
    if tie_left:
        put(img, x0, y0 + 1, asp[3])
        put(img, x0, y0 + 2, asp[2])
        put(img, x0, y0 + 3, asp[0])


def build_fallen_torch_quiver() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    pav = PAL["pavement"]
    cha = PAL["cha"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    fw = PAL["floorwood"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows on floor under quiver, strap, shafts, and 3 torch heads
    hspan(img, 2, 14, 13, ink[0])
    hspan(img, 3, 12, 14, pav[0])
    hspan(img, 4, 10, 15, pav[0])
    # Shadows under splayed shafts and cloth heads
    hspan(img, 15, 20, 13, pav[0])
    hspan(img, 21, 25, 5, pav[0])      # under upper torch head
    hspan(img, 25, 30, 10, pav[0])     # under middle torch head
    put(img, 27, 10, ink[0])
    put(img, 28, 10, ink[0])
    hspan(img, 19, 24, 15, pav[0])     # under lower torch head
    hspan(img, 20, 23, 15, ink[0])

    # 2. Leather quiver barrel lying horizontally on its side (x=1..14), slightly flared toward open mouth
    for x in range(1, 14):
        if x == 1:
            y_top, y_bot = 5, 11
        elif x <= 4:
            y_top, y_bot = 4, 12
        elif x <= 8:
            y_top, y_bot = 3, 12
        else:
            y_top, y_bot = 2, 13

        if x == 1:
            # Closed rounded leather end-cap on left
            vspan(img, x, y_top, y_bot, cha[0])
            put(img, x, 6, cha[2])
            put(img, x, 7, cha[3])
            put(img, x, 8, cha[2])
            continue

        put(img, x, y_top, cha[0])
        put(img, x, y_bot, cha[0])

        inner_h = y_bot - y_top - 1
        for dy in range(1, inner_h + 1):
            y = y_top + dy
            t = (dy - 1) / max(1, inner_h - 1)
            # Top-left lit 3/4 cylindrical leather shading (top plane ~35-40%, shaded curved front below)
            if t < 0.22:
                c = cha[5] if x < 10 else cha[6]
            elif t < 0.45:
                c = cha[4]
            elif t < 0.68:
                c = cha[3]
            elif t < 0.86:
                c = cha[2]
            else:
                c = cha[1]
            put(img, x, y, c)

    # Subtle leather seam/grain highlight along top-left ridge of quiver
    hspan(img, 5, 9, 4, cha[6])
    put(img, 7, 7, cha[4])
    put(img, 8, 8, cha[2])

    # Two sturdy dark leather & brass reinforcing bands around quiver at x=3 and x=10
    for bx, y_t, y_b in [(3, 4, 12), (10, 2, 13)]:
        put(img, bx, y_t, dw[0])
        put(img, bx, y_b, dw[0])
        for y in range(y_t + 1, y_b):
            rel = (y - y_t) / (y_b - y_t)
            if rel < 0.35:
                put(img, bx, y, dw[5])
            elif rel < 0.7:
                put(img, bx, y, dw[3])
            else:
                put(img, bx, y, dw[1])
        # Brass rivet / stud catch on upper-front of each band
        put(img, bx, y_t + 2, yel[4])
        put(img, bx, y_t + 3, yel[2])

    # 3. Open elliptical mouth collar at right end of quiver (x=12..15, y=2..13)
    # Rolled outer leather lip on left arc of opening (x=12)
    put(img, 12, 2, cha[0])
    put(img, 12, 3, cha[6])
    put(img, 12, 4, cha[6])
    put(img, 12, 5, cha[5])
    vspan(img, 12, 6, 8, cha[4])
    vspan(img, 12, 9, 10, cha[3])
    put(img, 12, 11, cha[2])
    put(img, 12, 12, cha[1])
    put(img, 12, 13, cha[0])

    # Top and bottom rims of open mouth (x=13..15)
    hspan(img, 13, 14, 2, cha[0])
    put(img, 13, 3, cha[5])
    put(img, 14, 3, cha[4])
    put(img, 15, 3, cha[0])
    vspan(img, 15, 4, 11, cha[0])
    put(img, 15, 12, cha[0])
    hspan(img, 13, 14, 13, cha[0])
    put(img, 13, 12, cha[1])
    put(img, 14, 12, cha[1])

    # Dark hollow interior of quiver mouth (x=13..15, y=4..11)
    rect(img, 13, 4, 14, 11, ink[0])
    vspan(img, 13, 4, 5, dw[1])  # subtle interior top shadow wall

    # 4. Three wooden torch shafts spilling out of the dark quiver mouth at splayed angles
    # --- Torch 1 (Upper-right angled shaft + cloth head) ---
    # Shaft from (13, 5..6) -> (20, 2..3)
    hspan(img, 13, 15, 5, ced[5])
    hspan(img, 13, 15, 6, fw[2])

    hspan(img, 16, 17, 3, wd[0])
    hspan(img, 16, 17, 4, ced[5])
    hspan(img, 16, 17, 5, fw[2])
    hspan(img, 16, 17, 6, wd[0])

    hspan(img, 18, 20, 2, wd[0])
    hspan(img, 18, 20, 3, ced[5])
    hspan(img, 18, 20, 4, fw[2])
    hspan(img, 18, 19, 5, wd[0])

    put(img, 20, 1, asp[0])
    put(img, 20, 2, asp[3])
    put(img, 20, 3, asp[1])
    put(img, 20, 4, asp[0])
    draw_cloth_torch_head(img, 21, 0, tie_left=True)

    # --- Torch 2 (Middle straight-right longest shaft + cloth head) ---
    hspan(img, 17, 23, 6, wd[0])
    hspan(img, 13, 24, 7, ced[5])
    put(img, 19, 7, ced[6])  # wood grain highlight
    put(img, 20, 7, ced[6])
    hspan(img, 13, 24, 8, fw[2])
    put(img, 17, 8, fw[3])
    hspan(img, 17, 23, 9, wd[0])

    put(img, 24, 6, asp[0])
    put(img, 24, 7, asp[3])
    put(img, 24, 8, asp[1])
    put(img, 24, 9, asp[0])
    draw_cloth_torch_head(img, 25, 5, tie_left=True)

    # --- Torch 3 (Lower foreground down-right shaft + cloth head) ---
    hspan(img, 13, 14, 9, ced[5])
    hspan(img, 13, 14, 10, fw[2])

    hspan(img, 15, 16, 9, wd[0])
    hspan(img, 15, 16, 10, ced[5])
    hspan(img, 15, 16, 11, fw[2])
    hspan(img, 15, 16, 12, wd[0])

    hspan(img, 17, 18, 10, wd[0])
    hspan(img, 17, 18, 11, ced[5])
    hspan(img, 17, 18, 12, fw[2])
    hspan(img, 17, 18, 13, wd[0])

    put(img, 19, 10, asp[0])
    put(img, 19, 14, asp[0])
    draw_cloth_torch_head(img, 19, 10, tie_left=True)

    # 5. Fallen leather shoulder strap & small brass buckle curled in front of quiver (x=4..11, y=13..14)
    put(img, 4, 13, dw[4])
    hspan(img, 5, 10, 13, dw[4])
    hspan(img, 5, 10, 14, dw[0])
    put(img, 4, 14, dw[0])
    put(img, 11, 13, dw[0])
    # Brass buckle in middle of strap
    put(img, 7, 13, yel[5])
    put(img, 8, 13, yel[3])
    put(img, 7, 14, yel[1])

    return img


def draw_front_wheel(img: Image.Image, x0: int, y0: int) -> None:
    """Draws a 5x4 squat cylindrical iron wheel with top axle bracket at (x0..x0+4, y0..y0+3)."""
    st = PAL["steel"]
    # Iron axle bracket bolted to plank underside/front (y0)
    put(img, x0 + 1, y0, st[1])
    put(img, x0 + 2, y0, st[4])
    put(img, x0 + 3, y0, st[1])

    # Upper wheel cylinder & rim (y0 + 1)
    put(img, x0, y0 + 1, st[0])
    put(img, x0 + 1, y0 + 1, st[5])
    put(img, x0 + 2, y0 + 1, st[4])
    put(img, x0 + 3, y0 + 1, st[2])
    put(img, x0 + 4, y0 + 1, st[0])

    # Lower wheel cylinder & center bright axle pin (y0 + 2)
    put(img, x0, y0 + 2, st[0])
    put(img, x0 + 1, y0 + 2, st[3])
    put(img, x0 + 2, y0 + 2, st[6])
    put(img, x0 + 3, y0 + 2, st[1])
    put(img, x0 + 4, y0 + 2, st[0])

    # Rounded squat bottom iron tread (y0 + 3)
    hspan(img, x0 + 1, x0 + 3, y0 + 3, st[0])


def build_miners_knee_cart() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    pav = PAL["pavement"]
    st = PAL["steel"]
    ced = PAL["cedar"]
    cha = PAL["cha"]
    wd = PAL["wood"]
    fw = PAL["floorwood"]

    # 1. Ground contact shadows (keeping gaps around wheel bottoms so all 4 wheel silhouettes pop)
    hspan(img, 4, 6, 15, ink[0])       # under front-left wheel
    put(img, 3, 15, pav[0])
    put(img, 7, 15, pav[0])
    hspan(img, 16, 18, 15, ink[0])     # under front-right wheel
    put(img, 15, 15, pav[0])
    put(img, 19, 15, pav[0])
    hspan(img, 9, 11, 14, pav[0])      # under rear-left wheel
    hspan(img, 7, 15, 13, pav[0])      # soft shadow under low plank clearance
    hspan(img, 21, 24, 12, pav[0])     # under rear-right wheel
    put(img, 22, 12, ink[0])
    put(img, 23, 12, ink[0])
    hspan(img, 27, 29, 11, pav[0])     # subtle floor shadow below pull handle

    # 2. Rear squat iron wheels peeking out under the back corners of the board
    # Rear-left wheel peeking out under far underside (x=9..12, y=11..13), shaded darker for depth
    hspan(img, 9, 12, 11, st[0])
    put(img, 9, 12, st[0])
    put(img, 10, 12, st[3])
    put(img, 11, 12, st[2])
    put(img, 12, 12, st[0])
    hspan(img, 10, 11, 13, st[0])

    # Rear-right wheel peeking out under back-right corner (x=21..24, y=8..11)
    hspan(img, 22, 23, 8, st[1])
    put(img, 21, 9, st[0])
    put(img, 22, 9, st[4])
    put(img, 23, 9, st[3])
    put(img, 24, 9, st[0])
    put(img, 21, 10, st[0])
    put(img, 22, 10, st[2])
    put(img, 23, 10, st[5])
    put(img, 24, 10, st[0])
    hspan(img, 22, 23, 11, st[0])

    # 3. Low Oak Plank Cart Deck in strict 3/4 top-down view (horizontal front & rear edges)
    # Top plane (y=4..9) with subtle right-end depth face (x=20..23)
    hspan(img, 5, 22, 4, ced[0])  # rear plank outline

    # y=5..9 top plane oak fill
    row_spans = [
        (5, 4, 22, ced[5]),
        (6, 3, 21, ced[5]),
        (7, 3, 21, ced[3]),  # horizontal plank seam across oak board
        (8, 2, 20, ced[5]),
        (9, 2, 20, ced[6]),  # bright front top bevel of oak plank
    ]
    for y, xl, xr, fill_c in row_spans:
        put(img, xl, y, ced[0])
        hspan(img, xl + 1, xr, y, fill_c)

    # Oak wood grain variations on visible deck aprons (left, right, front)
    put(img, 4, 6, ced[6])
    put(img, 3, 8, ced[6])
    hspan(img, 18, 20, 8, ced[4])
    hspan(img, 19, 21, 6, ced[4])
    put(img, 11, 9, ced[5])
    put(img, 16, 9, ced[5])

    # Front vertical face of thick oak plank (y=10..11, x=2..20)
    put(img, 2, 10, ced[0])
    for x in range(3, 20):
        c = ced[3] if x < 13 else ced[2]
        if x in (8, 14):
            c = ced[1]  # wood grain notch
        put(img, x, 10, c)
    put(img, 20, 10, ced[0])
    hspan(img, 2, 20, 11, ced[0])

    # Right-side vertical end thickness of oak plank (x=20..23, shaded darker)
    put(img, 23, 5, ced[0])
    put(img, 23, 6, ced[1])
    put(img, 23, 7, ced[0])
    put(img, 22, 7, ced[2])
    put(img, 22, 8, ced[0])
    put(img, 21, 8, ced[2])
    put(img, 21, 9, ced[1])
    put(img, 21, 10, ced[0])

    # Iron corner bolt heads on top of oak deck corners
    put(img, 4, 8, st[3])
    put(img, 19, 8, st[3])
    put(img, 21, 5, st[3])

    # 4. Two front squat iron wheels bolted below front corners (x=3..7 and x=15..19, y=11..14)
    draw_front_wheel(img, 3, 11)
    draw_front_wheel(img, 15, 11)

    # 5. Short Pull Handle extending from right end of oak cart (x=20..31, y=3..9)
    # Iron mounting yoke bolted to right end of plank
    put(img, 20, 6, st[4])
    put(img, 21, 6, st[5])
    put(img, 21, 7, st[2])
    put(img, 22, 6, st[5])
    put(img, 22, 7, st[2])

    # Short iron pull shaft extending right (x=23..27, y=5..8)
    hspan(img, 24, 27, 5, st[0])
    hspan(img, 23, 27, 6, st[5])
    hspan(img, 23, 27, 7, st[2])
    hspan(img, 25, 27, 8, st[0])

    # Wooden T-bar pull grip at end (x=26..31, y=3..9), angled parallel to 3/4 right cart edge
    hspan(img, 29, 30, 3, wd[0])
    put(img, 28, 4, wd[0])
    put(img, 29, 4, ced[6])
    put(img, 30, 4, fw[3])
    put(img, 31, 4, wd[0])

    put(img, 28, 5, wd[0])
    put(img, 29, 5, ced[5])
    put(img, 30, 5, fw[2])
    put(img, 31, 5, wd[0])

    # Center iron T-collar clamping wooden crossbar at (28..29, 6..7)
    put(img, 28, 6, st[6])
    put(img, 29, 6, st[3])
    put(img, 30, 6, wd[0])
    put(img, 28, 7, st[4])
    put(img, 29, 7, st[1])
    put(img, 30, 7, wd[0])

    # Lower half of wooden T-bar grip (x=26..29, y=7..9)
    put(img, 27, 7, ced[5])
    put(img, 26, 8, wd[0])
    put(img, 27, 8, ced[5])
    put(img, 28, 8, fw[2])
    put(img, 29, 8, wd[0])
    hspan(img, 27, 28, 9, wd[0])

    # 6. Padded Deep-Brown Leather Knee Cushion sitting on top of the oak deck (x=5..19, y=1..7)
    # Cast contact shadow of cushion onto golden-oak deck along front & right base
    hspan(img, 6, 17, 8, ced[3])
    put(img, 18, 7, ced[2])
    put(img, 19, 6, ced[2])

    # Unified bolstered rectangular cushion block with central stitched ridge & twin contoured knee rests
    hspan(img, 7, 18, 1, cha[0])  # top rear outline

    # y=2: Lit top-back bolster ridge of leather cushion
    put(img, 6, 2, cha[0])
    hspan(img, 7, 11, 2, cha[5])
    put(img, 8, 2, cha[6])        # specular top-left leather sheen
    put(img, 9, 2, cha[6])
    put(img, 12, 2, cha[5])       # central padded divider ridge
    hspan(img, 13, 17, 2, cha[4])
    put(img, 14, 2, cha[5])
    put(img, 18, 2, cha[3])
    put(img, 19, 2, cha[0])

    # y=3..4: Twin rectangular quilted/molded knee troughs separated by central padded seam (no round rings)
    # y=3
    put(img, 6, 3, cha[0])
    put(img, 7, 3, cha[5])        # left outer bolster
    hspan(img, 8, 11, 3, cha[2])  # left ergonomic knee hollow (subtle leather shading)
    put(img, 11, 3, cha[3])
    put(img, 12, 3, cha[5])       # center bolster ridge
    hspan(img, 13, 16, 3, cha[2]) # right ergonomic knee hollow
    put(img, 16, 3, cha[3])
    put(img, 17, 3, cha[4])       # right outer bolster
    put(img, 18, 3, cha[2])       # right cushion side face
    put(img, 19, 3, cha[0])

    # y=4
    put(img, 5, 4, cha[0])
    put(img, 6, 4, cha[5])        # left outer bolster
    hspan(img, 7, 10, 4, cha[3])  # lower slope of left knee rest
    put(img, 8, 4, cha[2])
    put(img, 11, 4, cha[4])       # center bolster ridge
    put(img, 12, 4, cha[3])       # center stitched seam line
    hspan(img, 13, 16, 4, cha[3]) # lower slope of right knee rest
    put(img, 14, 4, cha[2])
    put(img, 17, 4, cha[3])       # right outer bolster
    put(img, 18, 4, cha[1])       # right cushion side face
    put(img, 19, 4, cha[0])

    # y=5: Rounded front padded leather bolster lip across cushion width
    put(img, 5, 5, cha[0])
    hspan(img, 6, 10, 5, cha[4])
    put(img, 6, 5, cha[5])
    put(img, 11, 5, cha[3])       # center seam dip
    hspan(img, 12, 16, 5, cha[3])
    put(img, 13, 5, cha[4])
    put(img, 17, 5, cha[2])
    put(img, 18, 5, cha[0])

    # y=6: Thick vertical front face of leather cushion with tan upholstery stitch dots
    put(img, 5, 6, cha[0])
    hspan(img, 6, 16, 6, cha[1])
    for sx in (7, 10, 13, 16):
        put(img, sx, 6, cha[4])   # leather saddle stitching / brass tack detail
    put(img, 11, 6, cha[0])       # center seam crease
    put(img, 17, 6, cha[1])
    put(img, 18, 6, cha[0])

    # y=7: Bottom outline of leather cushion resting squarely on golden oak deck
    hspan(img, 5, 17, 7, cha[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fallen-torch-quiver": (build_fallen_torch_quiver(), (32, 16)),
        "fa-miners-knee-cart": (build_miners_knee_cart(), (32, 16)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, sprite_id, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()