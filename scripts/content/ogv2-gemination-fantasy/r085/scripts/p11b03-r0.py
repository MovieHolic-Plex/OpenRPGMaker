import math
import os
import random
import sys
from pathlib import Path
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


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 size, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_giants_belt_pulley() -> Image.Image:
    """
    32x32 strict 3/4 top-down sprite:
    Big iron pulley wheel with a grooved 3/4 rim and 6 radial spokes mounted in a
    sturdy timber frame, with a wide saddle-leather belt looped around the grooved
    wheel and hanging down with a square brass clasp facing forward.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Opaque soft contact shadow beneath wooden frame and hanging belt
    hspan(img, 3, 28, 27, pavement[0])
    hspan(img, 5, 26, 27, asphalt[0])
    hspan(img, 7, 24, 28, pavement[0])
    hspan(img, 18, 25, 30, pavement[0])
    hspan(img, 19, 24, 30, ink[0])

    # 2. Back wooden axle cross-beam (aligned with axle height y=11..15 so upper spoke cutouts stay open)
    hspan(img, 5, 26, 11, wood[0])
    hspan(img, 5, 26, 12, cedar[3])
    hspan(img, 5, 26, 13, cedar[2])
    hspan(img, 5, 26, 14, wood[2])
    hspan(img, 5, 26, 15, wood[0])

    # 3. Big iron pulley wheel - 3/4 back flange & recessed dark groove channel
    # Back flange centered at (13, 9), r_sq = 68 (golden 17x17 pixel circle)
    cx = 13
    cy_back = 9
    cy_front = 13

    for y in range(1, 18):
        for x in range(5, 22):
            dx = x - cx
            dy = y - cy_back
            d2 = dx * dx + dy * dy
            if d2 <= 68:
                if d2 >= 50:
                    px(img, x, y, steel[0])
                elif d2 >= 36:
                    if dx <= 0 and dy <= 0:
                        px(img, x, y, steel[5])
                    elif dx <= 3:
                        px(img, x, y, steel[4])
                    else:
                        px(img, x, y, steel[3])

    # Recessed groove channel between back flange (cy=9) and front flange (cy=13)
    for cy_g in (10, 11, 12):
        for y in range(2, 17):
            for x in range(5, 22):
                dx = x - cx
                dy = y - cy_g
                d2 = dx * dx + dy * dy
                if 34 <= d2 <= 62:
                    if d2 >= 53:
                        # Outer border of the recessed groove trough
                        px(img, x, y, steel[0])
                    else:
                        shade = steel[1] if (cy_g <= 10 or dx < 0) else steel[2]
                        px(img, x, y, shade)

    # Carve 1px V-groove indent on the left outer profile at y=10..11 so the grooved rim silhouette pops
    px(img, 5, 10, TRANSPARENT)
    px(img, 5, 11, TRANSPARENT)
    px(img, 6, 10, steel[0])
    px(img, 6, 11, steel[0])
    px(img, 7, 10, steel[1])
    px(img, 7, 11, steel[1])

    # 4. Wide leather belt wrapping inside the top-right groove of the pulley wheel
    # Drawn before the front wheel flange so the front steel flange naturally overlaps it
    for y in range(2, 13):
        for x in range(12, 26):
            dx = x - cx
            dy = y - 10.5
            d2 = dx * dx + dy * dy
            if 34 <= d2 <= 74 and x >= 12:
                if d2 >= 64 or x == 12:
                    px(img, x, y, brick[0])
                elif y <= 4:
                    px(img, x, y, rooftile[5] if x <= 16 else rooftile[4])
                elif y <= 7:
                    px(img, x, y, rooftile[4] if x <= 20 else rooftile[3])
                else:
                    px(img, x, y, rooftile[3] if x <= 22 else brick[2])

    # Smooth right-hand wrap of the belt coming out of the groove at x=19..25, y=6..12
    hspan(img, 19, 22, 5, brick[0])
    px(img, 23, 6, brick[0])
    px(img, 24, 7, brick[0])
    vspan(img, 25, 8, 12, brick[0])
    hspan(img, 19, 22, 6, rooftile[5])
    hspan(img, 19, 23, 7, rooftile[4])
    hspan(img, 19, 24, 8, rooftile[4])
    hspan(img, 19, 24, 9, rooftile[4])
    hspan(img, 19, 24, 10, rooftile[3])
    px(img, 24, 8, brick[2])
    px(img, 24, 9, brick[2])
    px(img, 24, 10, brick[2])

    # 5. Front spoked face of the big iron pulley wheel (centered at (13, 13), r_sq = 68)
    # First clear the inner open wheel area so upper spoke wedges reveal crisp alpha=0 / back frame
    for y in range(5, 22):
        for x in range(5, 22):
            dx = x - cx
            dy = y - cy_front
            d2 = dx * dx + dy * dy
            if d2 < 30:
                if 11 <= y <= 15:
                    # Recessed shadow on back wooden beam visible through mid spoke holes
                    px(img, x, y, wood[1] if y <= 14 else wood[0])
                else:
                    px(img, x, y, TRANSPARENT)

    # Outer front iron rim & inner rim border
    for y in range(5, 22):
        for x in range(5, 22):
            dx = x - cx
            dy = y - cy_front
            d2 = dx * dx + dy * dy
            if 30 <= d2 <= 68:
                if d2 >= 52:
                    # Keep the V-notch at (5, 11) clean on the left edge
                    if not (x == 5 and y == 11):
                        px(img, x, y, steel[0])
                elif d2 <= 36:
                    px(img, x, y, steel[0])
                else:
                    # Shaded metallic wheel tire (top-left lit, bottom-right shaded)
                    light = -dx - dy
                    if light >= 5:
                        px(img, x, y, steel[6])
                    elif light >= 1:
                        px(img, x, y, steel[5])
                    elif light >= -3:
                        px(img, x, y, steel[4])
                    elif light >= -7:
                        px(img, x, y, steel[3])
                    else:
                        px(img, x, y, steel[2])

    # Restore V-groove outer indent border at (6, 11)
    px(img, 5, 11, TRANSPARENT)
    px(img, 6, 11, steel[0])

    # 6 radial iron spokes (9, 11, 1, 3, 5, 7 o'clock) with crisp 2px thickness & lighting
    # Left spoke (9 o'clock)
    for sx in (8, 9, 10):
        px(img, sx, 13, steel[5])
        px(img, sx, 14, steel[2])
    # Right spoke (3 o'clock)
    for sx in (16, 17, 18):
        px(img, sx, 13, steel[4])
        px(img, sx, 14, steel[2])
    # Top-left spoke (11 o'clock)
    for sx, sy in ((10, 8), (11, 9), (11, 10), (12, 10)):
        px(img, sx, sy, steel[5])
    for sx, sy in ((9, 9), (10, 9), (10, 10)):
        px(img, sx, sy, steel[3])
    # Top-right spoke (1 o'clock)
    for sx, sy in ((16, 8), (15, 9), (15, 10), (14, 10)):
        px(img, sx, sy, steel[5])
    for sx, sy in ((17, 9), (16, 9), (16, 10)):
        px(img, sx, sy, steel[2])
    # Bottom-left spoke (7 o'clock)
    for sx, sy in ((10, 18), (11, 17), (11, 16)):
        px(img, sx, sy, steel[4])
    for sx, sy in ((9, 17), (10, 17), (10, 16)):
        px(img, sx, sy, steel[2])
    # Bottom-right spoke (5 o'clock)
    for sx, sy in ((16, 18), (15, 17), (15, 16)):
        px(img, sx, sy, steel[3])
    for sx, sy in ((17, 17), (16, 17), (16, 16)):
        px(img, sx, sy, steel[1])

    # Central iron hub (5x5 rounded square at x=11..15, y=11..15)
    rect(img, 11, 11, 15, 15, steel[0])
    for corner in ((11, 11), (15, 11), (11, 15), (15, 15)):
        px(img, corner[0], corner[1], steel[1])
    rect(img, 12, 12, 14, 14, steel[3])
    px(img, 12, 12, steel[5])
    px(img, 13, 12, steel[5])
    px(img, 12, 13, steel[5])
    px(img, 14, 14, steel[2])
    px(img, 13, 13, steel[6])  # Bright center axle bolt

    # 6. Sturdy 3/4 top-down wooden frame (base sill, left & right uprights, front axle stanchion)
    # Heavy 3/4 wooden base sill (x=1..30, y=21..26)
    hspan(img, 1, 30, 21, wood[0])
    # 3/4 top plane of wooden base (y=22..23)
    hspan(img, 2, 15, 22, cedar[6])
    hspan(img, 16, 29, 22, cedar[5])
    hspan(img, 2, 18, 23, cedar[5])
    hspan(img, 19, 29, 23, cedar[4])
    # Front face of wooden base (y=24..26)
    hspan(img, 2, 29, 24, cedar[3])
    hspan(img, 4, 11, 24, cedar[4])
    hspan(img, 15, 20, 24, cedar[4])
    hspan(img, 2, 29, 25, cedar[2])
    hspan(img, 7, 13, 25, wood[4])
    hspan(img, 1, 30, 26, wood[0])
    vspan(img, 1, 21, 26, wood[0])
    vspan(img, 30, 21, 26, wood[0])

    # Left wooden upright post (x=1..5, y=7..23) with clear 3/4 top plane (y=7..9)
    hspan(img, 1, 5, 7, wood[0])
    rect(img, 2, 8, 4, 9, cedar[5])
    px(img, 2, 8, cedar[6])
    px(img, 3, 8, cedar[6])
    px(img, 4, 9, cedar[4])
    hspan(img, 2, 4, 10, cedar[3])  # Front top bevel edge
    for y in range(11, 23):
        px(img, 2, y, cedar[5] if y < 19 else cedar[4])
        px(img, 3, y, cedar[4] if y < 20 else cedar[3])
        px(img, 4, y, cedar[2])
    vspan(img, 1, 7, 25, wood[0])
    vspan(img, 5, 7, 21, wood[0])
    hspan(img, 2, 4, 23, cedar[3])  # Mortise joint into base top plane
    px(img, 3, 12, steel[5])        # Iron frame bolt
    px(img, 3, 13, steel[1])

    # Right wooden upright post (x=26..30, y=7..23) with clear 3/4 top plane (y=7..9)
    hspan(img, 26, 30, 7, wood[0])
    rect(img, 27, 8, 29, 9, cedar[4])
    px(img, 27, 8, cedar[5])
    px(img, 28, 8, cedar[5])
    px(img, 29, 9, cedar[3])
    hspan(img, 27, 29, 10, cedar[2])
    for y in range(11, 23):
        px(img, 27, y, cedar[4] if y < 18 else cedar[3])
        px(img, 28, y, cedar[3] if y < 19 else cedar[2])
        px(img, 29, y, wood[3])
    vspan(img, 26, 7, 21, wood[0])
    vspan(img, 30, 7, 25, wood[0])
    hspan(img, 27, 29, 23, cedar[2])
    px(img, 28, 12, steel[4])       # Iron frame bolt
    px(img, 28, 13, steel[1])

    # Front center wooden axle stanchion clamping the pulley hub from the base (x=11..15, y=15..23)
    vspan(img, 11, 15, 22, wood[0])
    vspan(img, 15, 15, 22, wood[0])
    for y in range(16, 23):
        px(img, 12, y, cedar[5] if y < 21 else cedar[4])
        px(img, 13, y, cedar[4] if y < 21 else cedar[3])
        px(img, 14, y, cedar[2])
    # Iron axle bearing collar at y=15..16 joining hub to wooden stanchion
    hspan(img, 12, 14, 15, steel[0])
    px(img, 12, 16, steel[4])
    px(img, 13, 16, steel[3])
    px(img, 14, 16, steel[2])
    hspan(img, 12, 14, 23, cedar[3])

    # 7. Rear hanging strap of the looped leather belt (x=16..19, y=20..27, shaded behind front strap)
    vspan(img, 16, 20, 27, brick[0])
    for y in range(20, 27):
        px(img, 17, y, brick[2])
        px(img, 18, y, brick[1])
    hspan(img, 16, 18, 27, brick[0])

    # 8. Foreground wide leather belt hanging straight down (x=19..25, y=11..29) + square brass clasp
    vspan(img, 19, 11, 28, brick[0])
    vspan(img, 25, 11, 28, brick[0])
    for y in range(11, 29):
        # Rich saddle leather shading across 5px interior (x=20..24)
        left_col = rooftile[5] if (y < 16 or y % 2 == 0) else rooftile[4]
        mid_col = rooftile[4] if y < 17 else (rooftile[3] if y < 25 else brick[3])
        right_col = rooftile[3] if y < 15 else brick[2]
        px(img, 20, y, left_col)
        px(img, 21, y, mid_col)
        px(img, 22, y, mid_col)
        px(img, 23, y, mid_col if y < 18 else brick[3])
        px(img, 24, y, right_col)

    # Tapered rounded belt tip at y=28..29
    px(img, 19, 28, TRANSPARENT)
    px(img, 25, 28, TRANSPARENT)
    px(img, 20, 28, brick[0])
    px(img, 24, 28, brick[0])
    hspan(img, 21, 23, 28, brick[3])
    hspan(img, 21, 23, 29, brick[0])

    # Belt punch holes above and below clasp
    px(img, 22, 15, brick[0])
    px(img, 22, 17, brick[0])
    px(img, 22, 26, brick[0])

    # Fold shadow crease directly beneath the clasp
    hspan(img, 20, 24, 25, brick[1])

    # Square brass clasp facing forward (x=19..25, y=19..24)
    rect(img, 19, 19, 25, 24, yellow[0])
    # Lit brass outer frame (x=20..24, y=20..23)
    hspan(img, 20, 24, 20, yellow[4])
    px(img, 20, 20, yellow[5])
    px(img, 21, 20, yellow[5])
    vspan(img, 20, 20, 23, yellow[4])
    px(img, 20, 21, yellow[5])
    vspan(img, 24, 20, 23, yellow[2])
    hspan(img, 20, 23, 23, yellow[3])
    px(img, 24, 23, yellow[2])
    # Recessed leather & brass prong inside square buckle (x=21..23, y=21..22)
    rect(img, 21, 21, 23, 22, brick[1])
    px(img, 22, 21, yellow[5])
    px(img, 22, 22, yellow[3])

    return img


def draw_miners_helmet_lunch_box() -> Image.Image:
    """
    32x32 strict 3/4 top-down sprite:
    Dented grey miner helmet turned upside down and used as a lunch bowl,
    containing a hearty sandwich and a glossy red apple inside, with a
    brass candle-holder clip clamped onto its left-front rim.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    foliage = PAL["foliage"]
    red = PAL["red"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Opaque soft contact shadow beneath the upside-down helmet dome
    hspan(img, 8, 25, 27, pavement[0])
    hspan(img, 10, 23, 27, ink[0])
    hspan(img, 9, 24, 28, pavement[0])
    hspan(img, 11, 22, 28, asphalt[0])

    # 2. Upside-down grey miner helmet - curved iron dome (front face y=14..26)
    cx_dome = 16.0
    cy_dome = 14.0
    rx_dome = 10.4
    ry_dome = 12.6

    for y in range(14, 28):
        for x in range(5, 28):
            # Subtle 1px silhouette dent on lower-right contour (y=21..22)
            eff_rx = rx_dome - (0.75 if (y in (21, 22) and x > 20) else 0.0)
            nx = (x - cx_dome) / eff_rx
            ny = (y - cy_dome) / ry_dome
            d = nx * nx + ny * ny
            if d <= 1.0:
                # Check if pixel is on outer boundary
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    tx, ty = x + ox, y + oy
                    t_rx = rx_dome - (0.75 if (ty in (21, 22) and tx > 20) else 0.0)
                    tnx = (tx - cx_dome) / t_rx
                    tny = (ty - cy_dome) / ry_dome
                    if tnx * tnx + tny * tny > 1.0 or ty > 26:
                        is_edge = True
                        break
                if y > 26:
                    continue
                if is_edge or y == 26:
                    px(img, x, y, steel[0])
                else:
                    # Top-left lit convex metallic shading
                    light = -nx * 1.15 - (ny - 0.35) * 0.9
                    if light > 0.55:
                        px(img, x, y, steel[6])
                    elif light > 0.20:
                        px(img, x, y, steel[5])
                    elif light > -0.18:
                        px(img, x, y, steel[4])
                    elif light > -0.52:
                        px(img, x, y, steel[3])
                    elif light > -0.82:
                        px(img, x, y, steel[2])
                    else:
                        px(img, x, y, steel[1])

    # Asymmetrical dents on the grey helmet dome (inverted shading: dark top-left wall, bright bottom-right lip)
    # Main crater dent on front-left-center (x=10..14, y=20..23)
    for sx, sy in ((11, 20), (12, 20), (13, 20), (10, 21), (11, 21), (10, 22)):
        px(img, sx, sy, steel[1] if sx <= 11 else steel[2])
    for sx, sy in ((12, 21), (11, 22), (12, 22)):
        px(img, sx, sy, steel[3])
    for sx, sy in ((13, 21), (13, 22), (14, 22), (11, 23), (12, 23), (13, 23)):
        px(img, sx, sy, steel[5])
    px(img, 13, 22, steel[6])

    # Secondary diagonal crease dent on upper-right shoulder (x=21..24, y=19..21)
    for sx, sy in ((21, 20), (22, 19), (23, 19)):
        px(img, sx, sy, steel[1])
    for sx, sy in ((22, 20), (23, 20), (22, 21)):
        px(img, sx, sy, steel[5])

    # 3. Upside-down helmet back brim & recessed bowl interior (3/4 top plane y=6..17)
    cx_brim = 16.2
    cy_brim = 12.0
    rx_outer = 12.6
    ry_outer = 5.6
    rx_inner = 10.0
    ry_inner = 4.1

    for y in range(6, 19):
        for x in range(2, 30):
            # Flared miner-helmet visor peak extending slightly wider on left-front (x=2..8, y=10..16)
            dx = x - cx_brim
            dy = y - cy_brim
            visor_boost = 1.6 if (dx < -4 and -2.0 <= dy <= 3.5) else 0.0
            no = (dx / (rx_outer + visor_boost)) ** 2 + (dy / ry_outer) ** 2
            ni = (dx / rx_inner) ** 2 + (dy / ry_inner) ** 2

            if no <= 1.0:
                if ni <= 1.0:
                    # Dark recessed helmet bowl interior (left wall shadowed, right wall catching light)
                    if dx < -2:
                        px(img, x, y, steel[0] if dy > 1 else steel[1])
                    elif dx < 4:
                        px(img, x, y, steel[1] if dy > 1 else steel[2])
                    else:
                        px(img, x, y, steel[2] if dy > 1.5 else steel[3])
                else:
                    # Back half of helmet brim (y <= 12) drawn before food
                    if y <= 13:
                        if no >= 0.82:
                            px(img, x, y, steel[0])
                        elif ni <= 1.22:
                            px(img, x, y, steel[0])
                        else:
                            px(img, x, y, steel[5] if dx < 0 else steel[4])

    # 4. Food inside the upside-down helmet bowl: Sandwich (left-center) & Apple (right)
    # --- Hearty Diagonal-Cut Sandwich (x=7..18, y=4..15) ---
    # Bottom bread slice tucked into bowl (x=8..17, y=12..15)
    hspan(img, 8, 17, 13, cream[4])
    hspan(img, 8, 17, 14, cedar[3])
    px(img, 8, 13, cedar[3])
    px(img, 17, 13, cedar[2])

    # Juicy ham/tomato filling layer (x=8..17, y=11..12)
    hspan(img, 8, 17, 12, red[3])
    hspan(img, 9, 13, 12, pink[4])
    hspan(img, 14, 16, 12, red[4])
    hspan(img, 8, 17, 11, pink[3])

    # Slice of yellow cheddar cheese peeking out (x=11..16, y=10..11)
    hspan(img, 11, 16, 11, yellow[4])
    px(img, 12, 11, yellow[5])
    px(img, 13, 11, yellow[5])
    hspan(img, 13, 16, 10, yellow[4])

    # Crisp ruffled green lettuce leaf frills (x=7..18, y=9..12)
    px(img, 7, 10, foliage[0])
    px(img, 7, 11, foliage[0])
    for lx, ly, col in (
        (8, 10, foliage[5]), (9, 10, foliage[6]), (10, 10, foliage[4]),
        (11, 10, foliage[5]), (12, 10, foliage[6]), (13, 10, foliage[3]),
        (14, 10, foliage[5]), (15, 10, foliage[6]), (16, 10, foliage[4]),
        (17, 10, foliage[5]), (18, 10, foliage[0]),
        (8, 11, foliage[4]), (9, 11, foliage[5]), (10, 11, foliage[3]),
        (14, 11, foliage[4]), (15, 11, foliage[5]), (17, 11, foliage[3]),
    ):
        px(img, lx, ly, col)

    # Top bread slice (3/4 top plane of sandwich: curved golden crust on back-left, diagonal cut front)
    bread_rows = {
        4: (10, 14),
        5: (8, 16),
        6: (7, 17),
        7: (7, 18),
        8: (7, 18),
        9: (8, 17),
    }
    for by, (bx0, bx1) in bread_rows.items():
        for bx in range(bx0, bx1 + 1):
            is_outer = (
                by == 4
                or bx == bx0
                or bx == bx1
                or (by == 5 and bx in (8, 9, 15, 16))
                or (by == 6 and bx in (7, 17))
                or (by == 9 and bx in (8, 17))
            )
            if is_outer:
                px(img, bx, by, cedar[0])
            elif by == 5 or bx == bx0 + 1:
                # Warm toasted golden bread crust rim
                px(img, bx, by, cedar[4] if bx <= 13 else cedar[3])
            elif by == 9:
                # Cut front edge of top bread slice
                px(img, bx, by, cream[3] if bx > 13 else cream[4])
            else:
                # Soft pale bread crumb interior
                px(img, bx, by, cream[6] if (bx + by <= 18) else cream[5])
    # Subtle bread crumb pores
    px(img, 11, 7, cream[4])
    px(img, 14, 7, cream[4])
    px(img, 13, 8, cream[3])

    # --- Plump Glossy Red Apple (x=18..26, y=4..15) ---
    cx_ap = 22.0
    cy_ap = 10.6
    rx_ap = 4.2
    ry_ap = 4.4
    for y in range(6, 16):
        for x in range(18, 27):
            nx = (x - cx_ap) / rx_ap
            ny = (y - cy_ap) / ry_ap
            # Slight apple crown indent near x=22, y=6..7
            indent = 0.18 if (abs(x - 22) <= 1 and y <= 8) else 0.0
            d = nx * nx + ny * ny + indent
            if d <= 1.0:
                if d >= 0.72:
                    px(img, x, y, red[0])
                else:
                    light = -nx - ny
                    if light > 0.65:
                        px(img, x, y, red[4])
                    elif light > -0.15:
                        px(img, x, y, red[3])
                    elif light > -0.75:
                        px(img, x, y, red[2])
                    else:
                        px(img, x, y, red[1])

    # Glossy specular highlight on apple's top-left cheek
    px(img, 20, 8, cream[6])
    px(img, 21, 8, red[5])
    px(img, 20, 9, red[5])
    # Top stem dimple
    px(img, 22, 7, red[1])
    # Brown apple stem (x=21..22, y=4..6)
    px(img, 22, 6, wood[3])
    px(img, 21, 5, wood[5])
    px(img, 22, 5, wood[0])
    px(img, 21, 4, wood[0])
    # Crisp green apple leaf (x=23..26, y=4..6)
    px(img, 23, 5, foliage[0])
    px(img, 24, 4, foliage[0])
    px(img, 25, 4, foliage[0])
    px(img, 26, 5, foliage[0])
    px(img, 24, 6, foliage[0])
    px(img, 25, 6, foliage[0])
    px(img, 24, 5, foliage[6])
    px(img, 25, 5, foliage[4])

    # 5. Front overhanging miner-helmet brim (drawn over lower food edges so food sits inside bowl)
    for y in range(11, 19):
        for x in range(2, 30):
            dx = x - cx_brim
            dy = y - cy_brim
            if dy < 0.2 and x > 7 and x < 26:
                continue
            visor_boost = 1.6 if (dx < -4 and -2.0 <= dy <= 3.5) else 0.0
            no = (dx / (rx_outer + visor_boost)) ** 2 + (dy / ry_outer) ** 2
            ni = (dx / rx_inner) ** 2 + (dy / ry_inner) ** 2

            if ni >= 0.96 and no <= 1.05:
                if ni < 1.18:
                    # Crisp dark inner rim lip bordering the sandwich and apple
                    px(img, x, y, steel[0])
                elif no > 0.86:
                    # Outer/lower edge of front brim + cast shadow onto dome below
                    px(img, x, y, steel[0] if (x <= 5 or x >= 27) else steel[2])
                    if y + 1 <= 24 and 7 <= x <= 25:
                        px(img, x, y + 1, steel[1])
                else:
                    # Lit 3/4 top surface of front brim & left visor peak
                    if dx < -3:
                        px(img, x, y, steel[6])
                    elif dx < 5:
                        px(img, x, y, steel[5])
                    else:
                        px(img, x, y, steel[4])

    # 6. Candle-holder clip mounted on the left-front helmet rim (x=1..7, y=7..14)
    # Brass clamp bracket gripping the grey helmet brim (x=5..7, y=10..13)
    rect(img, 5, 10, 7, 13, yellow[0])
    px(img, 5, 11, yellow[4])
    px(img, 6, 11, yellow[5])  # Bright brass clamp rivet
    px(img, 5, 12, yellow[3])
    px(img, 6, 12, yellow[2])

    # Cylindrical brass candle-socket tube on the outer clip (x=1..5, y=7..13)
    hspan(img, 2, 4, 7, yellow[0])
    vspan(img, 1, 8, 12, yellow[0])
    vspan(img, 5, 8, 12, yellow[0])
    hspan(img, 2, 4, 13, yellow[0])

    # Open top socket ring with dark hollow candle hole at (3, 8)
    px(img, 2, 8, yellow[5])
    px(img, 3, 8, ink[0])
    px(img, 4, 8, yellow[3])
    px(img, 2, 9, yellow[5])
    px(img, 3, 9, yellow[4])
    px(img, 4, 9, yellow[2])

    # Cylindrical socket body with vertical tension-clip slit
    for cy_c in (10, 11, 12):
        px(img, 2, cy_c, yellow[4])
        px(img, 3, cy_c, yellow[1] if cy_c < 12 else yellow[3])
        px(img, 4, cy_c, yellow[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-giants-belt-pulley": draw_giants_belt_pulley(),
        "fa-miners-helmet-lunch-box": draw_miners_helmet_lunch_box(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()