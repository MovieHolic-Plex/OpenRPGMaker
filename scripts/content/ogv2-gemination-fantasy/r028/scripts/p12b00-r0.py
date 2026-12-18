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


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def draw_ship_in_bottle() -> Image.Image:
    random.seed(16032)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the oak stand (shifted slightly bottom-right)
    hline(img, 5, 27, 30, col("ink", 0))
    put(img, 4, 30, col("ink", 1))
    put(img, 28, 30, col("ink", 1))
    vline(img, 28, 25, 29, col("ink", 0))
    put(img, 28, 24, col("ink", 1))
    put(img, 29, 27, col("ink", 1))
    put(img, 29, 28, col("ink", 1))
    put(img, 29, 29, col("ink", 1))

    # 2. Forked oak stand base board (3/4 top-down plinth: visible top plane y=22..26, front face y=27..29)
    # Back outline of base top plane
    hline(img, 4, 26, 21, col("wood", 0))
    # Side outlines of base board
    vline(img, 3, 22, 28, col("wood", 0))
    vline(img, 27, 22, 28, col("wood", 0))
    # Bottom outline of base board
    hline(img, 4, 26, 29, col("wood", 0))

    # Fill 3/4 top surface of oak base (y=22..25)
    for y in range(22, 26):
        for x in range(4, 27):
            if x <= 6:
                c = col("wood", 5) if y <= 23 else col("wood", 4)
            elif x >= 23:
                c = col("wood", 4) if y <= 23 else col("wood", 3)
            else:
                c = col("wood", 4)
            put(img, x, y, c)

    # Subtle oak woodgrain on top plane
    hline(img, 9, 13, 24, col("wood", 5))
    hline(img, 16, 21, 25, col("wood", 3))
    hline(img, 4, 5, 25, col("wood", 5))

    # Grounding shadow cast by the bottle belly onto the oak top plane
    hline(img, 8, 20, 22, col("wood", 2))
    hline(img, 9, 19, 23, col("wood", 3))
    # Subtle pale light caustic transmitted through clear glass onto center of stand
    hline(img, 13, 16, 23, col("wood", 4))

    # Bright 3/4 front bevel highlight separating top plane from front vertical face (y=26)
    hline(img, 4, 16, 26, col("wood", 6))
    hline(img, 17, 23, 26, col("wood", 5))
    hline(img, 24, 26, 26, col("wood", 4))

    # Front vertical face of oak base (y=27..28) with grain and right-side shading
    hline(img, 4, 15, 27, col("wood", 3))
    hline(img, 16, 26, 27, col("wood", 2))
    hline(img, 8, 12, 27, col("wood", 4))
    hline(img, 4, 13, 28, col("wood", 2))
    hline(img, 14, 26, 28, col("wood", 1))

    # 3. Back prong of the right Y-fork rising behind the bottle neck (x=22..25, y=6..8)
    hline(img, 23, 24, 6, col("wood", 0))
    for y in (7, 8):
        put(img, 22, y, col("wood", 0))
        put(img, 23, y, col("wood", 5))
        put(img, 24, y, col("wood", 3))
        put(img, 25, y, col("wood", 0))

    # 4. Broad pale clear glass bottle silhouette & pale clear interior fill
    # Column vertical spans (y_top_outline, y_bottom_outline) for broad bottle + shoulder + neck + lip
    bottle_spans = {}
    bottle_spans[2] = (7, 16)
    bottle_spans[3] = (5, 18)
    bottle_spans[4] = (4, 19)
    for x in range(5, 20):
        bottle_spans[x] = (3, 20)
    bottle_spans[20] = (4, 19)
    bottle_spans[21] = (6, 17)
    bottle_spans[22] = (8, 15)
    for x in range(23, 27):
        bottle_spans[x] = (9, 14)
    bottle_spans[27] = (8, 15)  # Flared glass lip collar

    # Base fill of pale clear glass interior
    for x, (yt, yb) in bottle_spans.items():
        for y in range(yt + 1, yb):
            # Pale clear glass gradient (brighter top-left, slightly cooler bottom-right)
            if y <= 6:
                c = col("glass", 6)
            elif x <= 8:
                c = col("coolwhite", 4) if y <= 11 else col("glass", 6)
            elif x >= 20:
                c = col("glass", 5) if y <= 12 else col("glass", 4)
            else:
                c = col("glass", 6) if y <= 9 else col("glass", 5)
            put(img, x, y, c)

    # Faint refraction of the left cradle's rear oak prong seen through the pale clear glass
    for y in range(8, 15):
        put(img, 6, y, col("tile", 5))
        put(img, 7, y, col("tile", 4))

    # Cool pale-aqua depth right behind the cream sails so both square sails read crisply at 1x
    for y in range(6, 14):
        for x in range(11, 18):
            if y <= 8 and 12 <= x <= 17:
                put(img, x, y, col("glass", 4))
            elif y == 9 and 12 <= x <= 16:
                put(img, x, y, col("glass", 4))
            elif 10 <= y <= 13 and 11 <= x <= 17:
                put(img, x, y, col("glass", 4))

    # Inner end of cork visible inside the clear glass neck (x=25..26, y=11..12)
    for x in (25, 26):
        put(img, x, 11, col("straw", 3))
        put(img, x, 12, col("tile", 4))

    # 5. Painted blue waves filling the bottom of the bottle (3/4 sea plane y=15..17, deep front y=18)
    for x in range(4, 22):
        yt, yb = bottle_spans[x]
        max_wave_y = min(18, yb - 2)
        if max_wave_y < 15:
            continue

        # Wavy 3/4 back surface edge (y=15)
        crest = x in (5, 6, 9, 10, 18, 19)
        put(img, x, 15, col("blue", 5) if crest else col("blue", 4))

        if max_wave_y >= 16:
            put(img, x, 16, col("blue", 3) if (x % 3 != 0) else col("blue", 4))
        if max_wave_y >= 17:
            c17 = col("blue", 2) if x >= 15 else col("blue", 3)
            put(img, x, 17, c17)
        if max_wave_y >= 18:
            c18 = col("blue", 1) if x < 16 else col("blue", 0)
            put(img, x, 18, c18)

    # Painted wave crests & whitecap swirls on the 3/4 water surface
    put(img, 6, 16, col("blue", 5))
    put(img, 7, 16, col("coolwhite", 5))
    put(img, 9, 17, col("blue", 4))
    put(img, 10, 17, col("blue", 5))
    put(img, 14, 17, col("blue", 4))
    put(img, 15, 17, col("blue", 5))
    put(img, 19, 16, col("blue", 5))

    # Thick lower inner clear-glass wall refraction strip (y = yb - 1) beneath the painted waves
    for x in range(5, 20):
        put(img, x, 19, col("glass", 5) if x <= 12 else col("glass", 4))
    put(img, 4, 18, col("glass", 5))
    put(img, 20, 18, col("glass", 3))
    put(img, 21, 16, col("glass", 3))

    # 6. Small brown-hulled ship inside with ONE tall mast and TWO square sails
    # Single tall mast centered at x=14
    vline(img, 14, 5, 14, col("wood", 0))
    put(img, 14, 5, col("wood", 2))  # Masthead finial

    # Upper square sail (topsail: x=13..16, y=6..8)
    topsail = [
        # y=6
        [(13, 6, ("cream", 5)), (14, 6, ("cream", 6)), (15, 6, ("cream", 6)), (16, 6, ("cream", 4))],
        # y=7
        [(13, 7, ("cream", 4)), (14, 7, ("cream", 6)), (15, 7, ("cream", 5)), (16, 7, ("cream", 3))],
        # y=8
        [(13, 8, ("cream", 2)), (14, 8, ("cream", 4)), (15, 8, ("cream", 3)), (16, 8, ("cream", 1))],
    ]
    for row in topsail:
        for sx, sy, (r_name, r_idx) in row:
            put(img, sx, sy, col(r_name, r_idx))

    # Row y=9 left open except for the single tall mast at (14, 9) so the two square sails separate cleanly

    # Lower square sail (mainsail: x=12..16, y=10..12)
    mainsail = [
        # y=10
        [
            (12, 10, ("cream", 5)),
            (13, 10, ("cream", 6)),
            (14, 10, ("cream", 6)),
            (15, 10, ("cream", 5)),
            (16, 10, ("cream", 4)),
        ],
        # y=11
        [
            (12, 11, ("cream", 4)),
            (13, 11, ("cream", 6)),
            (14, 11, ("cream", 5)),
            (15, 11, ("cream", 4)),
            (16, 11, ("cream", 3)),
        ],
        # y=12
        [
            (12, 12, ("cream", 2)),
            (13, 12, ("cream", 4)),
            (14, 12, ("cream", 3)),
            (15, 12, ("cream", 2)),
            (16, 12, ("cream", 1)),
        ],
    ]
    for row in mainsail:
        for sx, sy, (r_name, r_idx) in row:
            put(img, sx, sy, col(r_name, r_idx))

    # Row y=13 shows the single brown mast trunk at (14, 13) above the wooden deck

    # Small brown wooden hull sitting in the painted blue waves (x=11..18, y=14..16) + bowsprit
    # Bowsprit pointing right toward neck
    put(img, 19, 13, col("wood", 2))
    put(img, 20, 13, col("wood", 4))

    # 3/4 Deck & upper gunwale (y=14)
    put(img, 11, 14, col("floorwood", 4))  # Raised stern rail
    put(img, 12, 14, col("floorwood", 3))
    put(img, 13, 14, col("floorwood", 4))  # Lit deck
    put(img, 14, 14, col("wood", 1))       # Mast step
    put(img, 15, 14, col("floorwood", 4))  # Lit foredeck
    put(img, 16, 14, col("floorwood", 3))
    put(img, 17, 14, col("floorwood", 4))  # Bow rail
    put(img, 18, 14, col("wood", 2))       # Sharp clipper bow tip

    # Brown hull planks (y=15)
    put(img, 11, 15, col("wood", 1))
    put(img, 12, 15, col("floorwood", 3))
    put(img, 13, 15, col("floorwood", 3))
    put(img, 14, 15, col("floorwood", 2))
    put(img, 15, 15, col("floorwood", 2))
    put(img, 16, 15, col("floorwood", 1))
    put(img, 17, 15, col("wood", 1))

    # Lower hull nestled into the blue waves (y=16) + tiny foam wake
    put(img, 11, 16, col("blue", 5))
    put(img, 12, 16, col("wood", 1))
    put(img, 13, 16, col("floorwood", 1))
    put(img, 14, 16, col("floorwood", 1))
    put(img, 15, 16, col("wood", 0))
    put(img, 16, 16, col("wood", 0))
    put(img, 17, 16, col("coolwhite", 5))
    put(img, 18, 16, col("blue", 5))

    # 7. Foreground clear-glass specular highlights (3/4 top plane shine, thick punt rim, neck & lip)
    # Broad top-plane specular highlight strip along upper glass cylinder
    hline(img, 5, 13, 4, col("glass", 6))
    hline(img, 15, 19, 4, col("glass", 6))
    hline(img, 5, 12, 5, col("coolwhite", 5))
    put(img, 13, 5, col("glass", 6))
    hline(img, 15, 18, 5, col("coolwhite", 5))
    put(img, 19, 5, col("glass", 6))

    # Thick clear-glass left punt / base refraction & front curved sheen
    vline(img, 3, 6, 10, col("coolwhite", 5))
    vline(img, 3, 11, 15, col("glass", 6))
    vline(img, 3, 16, 17, col("glass", 5))
    put(img, 4, 5, col("coolwhite", 5))
    put(img, 4, 6, col("coolwhite", 5))
    vline(img, 5, 8, 11, col("coolwhite", 5))
    put(img, 19, 8, col("coolwhite", 4))
    put(img, 19, 9, col("coolwhite", 4))

    # Shoulder, neck & flared lip speculars
    put(img, 20, 5, col("glass", 6))
    put(img, 21, 7, col("glass", 6))
    hline(img, 23, 26, 10, col("coolwhite", 5))
    hline(img, 23, 26, 13, col("glass", 3))
    # Flared glass lip collar at x=27
    put(img, 27, 9, col("coolwhite", 5))
    put(img, 27, 10, col("glass", 6))
    put(img, 27, 11, col("glass", 5))
    put(img, 27, 12, col("glass", 5))
    put(img, 27, 13, col("glass", 3))
    put(img, 27, 14, col("glass", 2))

    # Crisp dark glass material outlines around the entire bottle silhouette
    for x, (yt, yb) in bottle_spans.items():
        top_c = col("glass", 1) if (5 <= x <= 18) else col("glass", 0)
        put(img, x, yt, top_c)
        put(img, x, yb, col("glass", 0))

    # Connect steep vertical steps along left base, right shoulder, and flared lip
    vline(img, 2, 7, 16, col("glass", 0))
    put(img, 3, 6, col("glass", 1))
    put(img, 3, 17, col("glass", 0))
    put(img, 21, 5, col("glass", 0))
    put(img, 21, 18, col("glass", 0))
    put(img, 22, 7, col("glass", 0))
    put(img, 22, 16, col("glass", 0))

    # 8. Cork stopper at the neck (x=28..30, y=9..14)
    hline(img, 28, 29, 9, col("cedar", 0))
    hline(img, 28, 29, 14, col("cedar", 0))
    vline(img, 30, 10, 13, col("cedar", 0))
    # Lit 3/4 top surface of cork
    put(img, 28, 10, col("cedar", 6))
    put(img, 29, 10, col("cedar", 5))
    # Mid & textured lower face of cork
    put(img, 28, 11, col("cedar", 5))
    put(img, 29, 11, col("cedar", 4))
    put(img, 28, 12, col("cedar", 3))  # Cork pore texture
    put(img, 29, 12, col("cedar", 4))
    put(img, 28, 13, col("cedar", 2))
    put(img, 29, 13, col("cedar", 1))

    # 9. Front prongs & upright posts of the forked oak stand wrapping in front of the bottle
    # Left fork front prong & stem (x=5..8, y=17..24)
    hline(img, 6, 7, 17, col("wood", 0))
    put(img, 5, 18, col("wood", 0))
    put(img, 6, 18, col("wood", 6))  # Lit 3/4 top bevel of front prong tip
    put(img, 7, 18, col("wood", 5))
    put(img, 8, 18, col("wood", 0))
    for y in range(19, 24):
        put(img, 5, y, col("wood", 0))
        put(img, 6, y, col("wood", 5) if y <= 21 else col("wood", 4))
        put(img, 7, y, col("wood", 3) if y <= 21 else col("wood", 2))
        put(img, 8, y, col("wood", 0))
    # Base join onto oak top surface
    put(img, 5, 24, col("wood", 2))
    put(img, 6, 24, col("wood", 4))
    put(img, 7, 24, col("wood", 2))
    put(img, 8, 24, col("wood", 1))

    # Right Y-fork front prong & stem cradling the bottle neck (x=22..25, y=12..24)
    hline(img, 23, 24, 12, col("wood", 0))
    put(img, 22, 13, col("wood", 0))
    put(img, 23, 13, col("wood", 6))  # Lit 3/4 top bevel of neck fork front prong
    put(img, 24, 13, col("wood", 5))
    put(img, 25, 13, col("wood", 0))
    for y in range(14, 24):
        put(img, 22, y, col("wood", 0))
        put(img, 23, y, col("wood", 5) if y <= 18 else col("wood", 4))
        put(img, 24, y, col("wood", 3) if y <= 18 else col("wood", 2))
        put(img, 25, y, col("wood", 0))
    # Base join onto oak top surface
    put(img, 22, 24, col("wood", 2))
    put(img, 23, 24, col("wood", 4))
    put(img, 24, 24, col("wood", 2))
    put(img, 25, 24, col("wood", 1))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-ship-in-bottle": (draw_ship_in_bottle(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()