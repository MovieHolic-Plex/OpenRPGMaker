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


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: out-of-palette RGB {(r, g, b)} at pixel {idx}")


def draw_mountain_prayer_seat() -> Image.Image:
    """32x32: Three unequal mountain peaks form the solid back of a slate chair,
    above a saffron seat pad and a broad stone foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kaw = PAL["kawara"]
    stn = PAL["stone"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the broad stone foot
    hline(img, 3, 28, 29, asp[0])
    put(img, 2, 29, pav[0])
    put(img, 29, 29, pav[0])
    hline(img, 5, 26, 30, pav[0])

    # 2. Broad stone foot (x=2..29, y=20..28) with clear 3/4 top ledge + carved front plinth
    # Back outline of stone foot wings
    hline(img, 3, 28, 20, stn[0])
    # Top plane of broad stone foot (y=21..23)
    for y in (21, 22, 23):
        put(img, 2, y, stn[0])
        put(img, 29, y, stn[0])
        for x in range(3, 29):
            if y == 21:
                c = stn[5] if x < 16 else stn[4]
            elif y == 22:
                c = stn[6] if x < 15 else (stn[5] if x < 24 else stn[4])
            else:
                # Front bevel lip of the broad stone foot top plane
                c = stn[6] if x < 18 else stn[5]
            put(img, x, y, c)
    # Top corner chamfers
    put(img, 2, 20, (0, 0, 0, 0))
    put(img, 29, 20, (0, 0, 0, 0))
    put(img, 3, 20, stn[0])
    put(img, 28, 20, stn[0])
    # Subtle masonry joint marks on top ledge
    put(img, 10, 23, stn[4])
    put(img, 21, 23, stn[3])
    # Cast shadow on stone foot directly beneath the slate chair & cushion
    hline(img, 4, 27, 22, stn[2])
    hline(img, 6, 26, 23, stn[3])
    hline(img, 3, 5, 23, stn[6])

    # Front elevation of broad stone foot (y=24..28)
    for y in range(24, 28):
        put(img, 2, y, stn[0])
        put(img, 29, y, stn[0])
        for x in range(3, 29):
            if x < 10:
                c = stn[4] if y < 27 else stn[3]
            elif x == 10:
                c = stn[2]  # left block seam
            elif x <= 20:
                # Carved recessed center plinth panel
                if y == 24:
                    c = stn[2]
                elif y in (25, 26):
                    c = stn[3] if x < 17 else stn[2]
                else:
                    c = stn[4] if x < 17 else stn[3]
            elif x == 21:
                c = stn[1]  # right block seam
            else:
                c = stn[2] if y < 26 else stn[1]
            put(img, x, y, c)
    # Highlights on carved front blocks
    hline(img, 3, 9, 24, stn[5])
    put(img, 11, 25, stn[4])
    put(img, 22, 24, stn[3])
    # Bottom outline of broad stone foot with crisp bevelled corners
    put(img, 2, 27, (0, 0, 0, 0))
    put(img, 29, 27, (0, 0, 0, 0))
    put(img, 3, 27, stn[0])
    put(img, 28, 27, stn[0])
    hline(img, 3, 28, 28, stn[0])

    # 3. Three unequal mountain peaks forming the solid slate chair back (x=5..26, y=1..15)
    # Peak 1 (left): apex (9, 4); Peak 2 (center tallest): apex (16, 1); Peak 3 (right lowest): apex (23, 6)
    peak_contour = {
        5: 9,
        6: 7,
        7: 6,
        8: 5,
        9: 4,
        10: 5,
        11: 7,
        12: 8,
        13: 6,
        14: 4,
        15: 2,
        16: 1,
        17: 2,
        18: 4,
        19: 7,
        20: 9,
        21: 8,
        22: 7,
        23: 6,
        24: 7,
        25: 9,
        26: 11,
    }

    left_slopes = {6, 7, 8, 13, 14, 15, 21, 22}
    apexes = {9, 16, 23}
    valleys = {12, 20}

    for x in range(5, 27):
        yt = peak_contour[x]
        for y in range(yt, 16):
            if x == 5 or x == 26 or y == yt:
                c = kaw[0]
            elif y == yt + 1:
                # 3/4 top-plane thickness of the carved slate mountain backrest (back row)
                if x in left_slopes or x in apexes:
                    c = kaw[7]
                else:
                    c = kaw[5]
            elif y == yt + 2:
                # 3/4 top-plane thickness (front bevel lip)
                if x in left_slopes or x in apexes:
                    c = kaw[6]
                else:
                    c = kaw[4]
            else:
                # Carved front mountain relief facets
                if x in apexes:
                    # Bright central ridge crest descending from each peak
                    c = kaw[6] if y < yt + 6 else kaw[5]
                elif x in valleys:
                    # Deep valley ravine separating the unequal peaks
                    c = kaw[1]
                elif x in left_slopes:
                    # Top-left lit mountain slope facet
                    c = kaw[5] if (x + y) % 5 == 0 else kaw[4]
                else:
                    # Shaded right mountain slope facet
                    c = kaw[3] if y < yt + 5 else kaw[2]
                    if x >= 24:
                        c = kaw[1] if y >= 12 else kaw[2]
            put(img, x, y, c)

        # Ensure unbroken 1px dark slate outline along steep 2px vertical climbs
        if x > 5:
            prev_yt = peak_contour[x - 1]
            if prev_yt - yt > 1:
                for uy in range(yt + 1, prev_yt):
                    put(img, x, uy, kaw[0])
            elif yt - prev_yt > 1:
                for uy in range(prev_yt + 1, yt):
                    put(img, x - 1, uy, kaw[0])

    # Overlapping ridge folds extending down from valleys for 3D craggy relief
    put(img, 11, 10, kaw[3])
    put(img, 13, 9, kaw[5])
    put(img, 13, 10, kaw[5])
    put(img, 19, 10, kaw[2])
    put(img, 21, 11, kaw[4])

    # 4. Slate chair side cheek blocks / low armrests & under-seat slate slab (y=12..21)
    hline(img, 5, 26, 21, kaw[0])
    # Left slate cheek (x=4..6, y=12..21)
    put(img, 4, 12, kaw[0])
    put(img, 5, 12, kaw[0])
    put(img, 6, 12, kaw[0])
    for y in range(13, 17):
        put(img, 4, y, kaw[0])
        put(img, 5, y, kaw[7] if y < 15 else kaw[6])  # lit 3/4 top face
        put(img, 6, y, kaw[5])
    for y in range(17, 21):
        put(img, 4, y, kaw[0])
        put(img, 5, y, kaw[4])  # front face
        put(img, 6, y, kaw[3])
    put(img, 4, 21, kaw[0])

    # Right slate cheek (x=25..27, y=12..21)
    put(img, 25, 12, kaw[0])
    put(img, 26, 12, kaw[0])
    put(img, 27, 12, kaw[0])
    for y in range(13, 17):
        put(img, 25, y, kaw[4])
        put(img, 26, y, kaw[5] if y < 15 else kaw[4])  # 3/4 top face
        put(img, 27, y, kaw[0])
    for y in range(17, 21):
        put(img, 25, y, kaw[2])  # shaded front face
        put(img, 26, y, kaw[1])
        put(img, 27, y, kaw[0])
    put(img, 27, 21, kaw[0])

    # 5. Saffron seat pad (x=6..25, y=13..21) with large visible 3/4 top plane + plump front bolster
    # Back crease where saffron cushion tucks against slate mountain backrest
    hline(img, 7, 24, 13, org[0])
    # Saffron seat pad top plane (y=14..17, x=6..25)
    for y in range(14, 18):
        put(img, 6, y, org[0])
        put(img, 25, y, org[0])
        for x in range(7, 25):
            if y == 14:
                c = org[3] if x < 18 else org[2]  # subtle backrest contact shading
            elif x < 13 and y in (15, 16):
                c = yel[4] if (x < 10 and y == 15) else org[5]
            elif x < 20:
                c = org[4]
            else:
                c = org[3]
            put(img, x, y, c)

    # Tufted meditation cushion dimples & silk highlights on top plane
    put(img, 12, 16, org[2])
    put(img, 13, 16, yel[4])
    put(img, 19, 16, org[2])
    put(img, 20, 16, org[5])

    # Plump rounded front bolster of saffron seat pad (y=18..21)
    put(img, 6, 18, org[0])
    put(img, 25, 18, org[0])
    for x in range(7, 25):
        c18 = yel[4] if x < 12 else (org[5] if x < 19 else org[4])
        put(img, x, 18, c18)

    put(img, 6, 19, org[0])
    put(img, 25, 19, org[0])
    for x in range(7, 25):
        c19 = org[4] if x < 11 else (org[3] if x < 19 else org[2])
        if x in (9, 13, 18, 22):
            c19 = yel[3] if x < 16 else org[4]  # subtle saffron brocade stitch
        put(img, x, 19, c19)

    put(img, 6, 20, org[0])
    put(img, 25, 20, org[0])
    for x in range(7, 25):
        c20 = org[2] if x < 15 else org[1]
        put(img, x, 20, c20)

    # Bottom outline of saffron seat pad
    hline(img, 7, 24, 21, org[0])

    return img


def draw_fanned_silver_pipe(
    img: Image.Image,
    x_top: int,
    y_top: int,
    x_base: int,
    y_base: int,
    width: int,
) -> None:
    """Draws one stout cylindrical silver reed pipe tilting from (x_base, y_base)
    to (x_top, y_top), topped with a 3/4 elliptical silver rim and dark oval mouth."""
    stl = PAL["steel"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]
    yel = PAL["yellow"]

    shaft_start = y_top + 3
    span = max(1, y_base - shaft_start)

    # 1. Cylindrical shaft with 3D specular highlight & dark steel[0] outlines
    prev_xl = None
    for y in range(shaft_start, y_base + 1):
        t = max(0.0, (y - shaft_start) / span)
        xl = int(round(x_top + (x_base - x_top) * t))
        near_base = y >= y_base - 2

        if width == 7:
            shades = (
                [stl[0], stl[4], stl[6], stl[5], stl[3], stl[1], stl[0]]
                if near_base
                else [stl[0], stl[5], cw[5], stl[6], stl[4], stl[2], stl[0]]
            )
        else:  # width == 8 (center pipe)
            shades = (
                [stl[0], stl[4], stl[6], stl[5], stl[4], stl[3], stl[1], stl[0]]
                if near_base
                else [stl[0], stl[5], cw[5], stl[6], stl[5], stl[4], stl[2], stl[0]]
            )

        for dx in range(width):
            put(img, xl + dx, y, shades[dx])

        #Decorative silver ring collar partway down each pipe
        if y == y_top + 8:
            put(img, xl + 1, y, stl[3])
            for dx in range(2, width - 2):
                put(img, xl + dx, y, cw[4] if dx <= 3 else stl[3])
            put(img, xl + width - 2, y, stl[1])

        # Reed sound-window slot on front face
        if y in (y_top + 11, y_top + 12):
            mid = width // 2
            put(img, xl + mid - 1, y, ink[0])
            put(img, xl + mid, y, stl[1])
        elif y == y_top + 13:
            mid = width // 2
            put(img, xl + mid - 1, y, cw[5])
            put(img, xl + mid, y, stl[6])

        prev_xl = xl

    # 2. Curved 3/4 brass/gold socket collar seating pipe into the red stand top plane
    bx = x_base
    put(img, bx, y_base, yel[0])
    put(img, bx + width - 1, y_base, yel[0])
    for dx in range(1, width - 1):
        c = yel[4] if dx <= 2 else (yel[3] if dx <= width - 3 else yel[1])
        put(img, bx + dx, y_base, c)
    for dx in range(1, width - 1):
        put(img, bx + dx, y_base + 1, yel[0] if dx in (1, width - 2) else yel[2])
    for dx in range(2, width - 2):
        put(img, bx + dx, y_base + 2, yel[0])

    # 3. 3/4 Top Elliptical Rim & Dark Oval Mouth (dy = 0..4 from y_top)
    if width == 7:
        hline(img, x_top + 1, x_top + 5, y_top, stl[0])
        row1 = [stl[0], cw[5], cw[4], stl[6], stl[5], stl[4], stl[0]]
        row2 = [stl[0], cw[5], ink[0], ink[0], ink[0], stl[1], stl[0]]
        row3 = [stl[0], stl[6], ink[0], ink[0], stl[0], stl[2], stl[0]]
        for dx in range(7):
            put(img, x_top + dx, y_top + 1, row1[dx])
            put(img, x_top + dx, y_top + 2, row2[dx])
            put(img, x_top + dx, y_top + 3, row3[dx])
        # Front curved silver rim lip
        front_lip = [stl[5], cw[5], cw[4], stl[5], stl[3]]
        for i, c in enumerate(front_lip):
            put(img, x_top + 1 + i, y_top + 4, c)
        hline(img, x_top + 2, x_top + 4, y_top + 5, stl[4])
    else:  # width == 8
        hline(img, x_top + 1, x_top + 6, y_top, stl[0])
        row1 = [stl[0], cw[5], cw[4], stl[6], stl[6], stl[5], stl[4], stl[0]]
        row2 = [stl[0], cw[5], ink[0], ink[0], ink[0], ink[0], stl[1], stl[0]]
        row3 = [stl[0], stl[6], ink[0], ink[0], ink[0], stl[0], stl[2], stl[0]]
        for dx in range(8):
            put(img, x_top + dx, y_top + 1, row1[dx])
            put(img, x_top + dx, y_top + 2, row2[dx])
            put(img, x_top + dx, y_top + 3, row3[dx])
        front_lip = [stl[5], cw[5], cw[5], cw[4], stl[5], stl[3]]
        for i, c in enumerate(front_lip):
            put(img, x_top + 1 + i, y_top + 4, c)
        hline(img, x_top + 2, x_top + 5, y_top + 5, stl[4])


def draw_silver_reed_pipe_stand() -> Image.Image:
    """32x48: Five stout silver pipes rise in a spreading fan from a red floor stand,
    with dark oval mouths on top and a gold band across the base."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    red = PAL["red"]
    mpl = PAL["maple"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    cx = 15.5

    # 1. Curved soft opaque contact shadow under the floor stand (y=44..46)
    for x in range(2, 30):
        nx = (x - cx) / 14.0
        if abs(nx) <= 1.0:
            curve = int(round(1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            yb = 44 + curve
            put(img, x, yb, asp[0] if abs(nx) < 0.82 else pav[0])
            if abs(nx) < 0.72:
                put(img, x, min(47, yb + 1), pav[0])

    # 2. Red floor stand body (y=23..45) with prominent 3/4 oval top deck,
    #    gold band across the base, and flared red foot
    # A) Flared red base foot below the gold band (x=2..29, y=40..45)
    for x in range(2, 30):
        nx = (x - cx) / 13.8
        curve = int(round(2.0 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
        y_top_foot = 40 + curve
        y_bot_foot = 43 + curve
        if x in (2, 29):
            for y in range(y_top_foot, y_bot_foot + 1):
                put(img, x, y, red[0])
        else:
            # 1px stepped 3/4 top bevel of flared foot
            bevel_c = red[5] if x < 12 else (red[4] if x < 21 else red[3])
            put(img, x, y_top_foot, bevel_c)
            # Front plinth wall of flared foot
            for y in range(y_top_foot + 1, y_bot_foot):
                if x < 9:
                    c = red[4]
                elif x < 18:
                    c = red[3]
                elif x < 24:
                    c = red[2]
                else:
                    c = mpl[1]
                put(img, x, y, c)
            put(img, x, y_bot_foot, red[0])

    # B) Main cylindrical/oval red floor stand drum (x=3..28, y=28..41)
    for x in range(3, 29):
        nx = (x - cx) / 12.8
        curve = int(round(2.2 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
        y_drum_bot = 39 + curve
        for y in range(28, y_drum_bot + 1):
            if x in (3, 28):
                c = red[0]
            elif x < 7:
                c = red[4]
            elif x < 11:
                c = red[5] if y < 35 else red[4]  # left cylinder highlight
            elif x < 18:
                c = red[3]
            elif x < 23:
                c = red[2]
            else:
                c = red[1]
            put(img, x, y, c)

    # C) Gold band across the base of the stand (4px tall, following 3/4 curve, x=3..28)
    stud_xs = {7, 13, 18, 24}
    for x in range(3, 29):
        nx = (x - cx) / 12.8
        curve = int(round(2.0 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
        yb0 = 36 + curve
        if x in (3, 28):
            for dy in range(4):
                put(img, x, yb0 + dy, yel[0])
        else:
            put(img, x, yb0, yel[1] if x < 20 else yel[0])
            if x < 7:
                c1, c2 = yel[4], yel[3]
            elif x < 12:
                c1, c2 = yel[5], yel[4]
            elif x < 19:
                c1, c2 = yel[4], yel[3]
            elif x < 24:
                c1, c2 = yel[3], yel[2]
            else:
                c1, c2 = yel[2], yel[1]
            if x in stud_xs:
                c1 = yel[5] if x < 20 else yel[4]
                c2 = yel[1]
            put(img, x, yb0 + 1, c1)
            put(img, x, yb0 + 2, c2)
            put(img, x, yb0 + 3, yel[0])

    # D) 3/4 Oval Top Deck of the Red Floor Stand (center (15.5, 28.0), rx=12.5, ry=5.0 -> y=23..33)
    rx, ry, cy = 12.6, 5.0, 28.0
    for y in range(23, 34):
        for x in range(3, 29):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Check if pixel is on the 1px outer rim of the ellipse
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - cx) / rx
                    ndy = (y + oy - cy) / ry
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    if y <= 28:
                        put(img, x, y, red[0])
                    else:
                        # Bright front bevel lip separating top plane from front drum face
                        lip_c = red[5] if x < 17 else (red[4] if x < 24 else red[3])
                        put(img, x, y, red[0] if x in (3, 28) else lip_c)
                        if x not in (3, 28):
                            put(img, x, y + 1, mpl[2] if x >= 18 else red[2])
                else:
                    # Smoothly lit 3/4 top deck surface
                    if x + y < 39:
                        put(img, x, y, red[5])
                    elif x < 21:
                        put(img, x, y, red[4])
                    else:
                        put(img, x, y, red[3])

    # Recessed dark mounting trough on top deck before seating pipes
    hline(img, 6, 25, 28, mpl[1])
    hline(img, 8, 23, 29, mpl[0])

    # 3. Five stout silver pipes rising in a spreading fan (drawn back-to-front in horseshoe arc)
    # Outer pair (leftmost & rightmost, leaning widest outward)
    draw_fanned_silver_pipe(img, x_top=1, y_top=10, x_base=4, y_base=27, width=7)
    draw_fanned_silver_pipe(img, x_top=24, y_top=10, x_base=21, y_base=27, width=7)

    # Mid-inner pair (taller, leaning moderately outward)
    draw_fanned_silver_pipe(img, x_top=6, y_top=5, x_base=8, y_base=28, width=7)
    draw_fanned_silver_pipe(img, x_top=19, y_top=5, x_base=17, y_base=28, width=7)

    # Center tallest pipe (straight & stoutest, slightly forward in the 3/4 arc)
    draw_fanned_silver_pipe(img, x_top=12, y_top=2, x_base=12, y_base=29, width=8)

    return img


def draw_whole_orange(img: Image.Image, x0: int, y0: int) -> None:
    """Draws a plump 6x6 whole orange fruit in 3/4 top-down view with top calyx dot."""
    org = PAL["orange"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]

    # 6x6 pixel grid: '.' transparent, '0'..'5' orange ramp, 'Y' bright highlight, 'G'/'g' top calyx
    pattern = [
        ".0000.",
        "0YGGT0",
        "054430",
        "043320",
        "022110",
        ".0000.",
    ]
    cmap = {
        "0": org[0],
        "1": org[1],
        "2": org[2],
        "3": org[3],
        "4": org[4],
        "5": org[5],
        "Y": yel[4],
        "T": org[4],
        "G": fol[2],
    }
    # Refine top row interior so only 1px is the green stem calyx button on top
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if dy == 1 and dx == 3:
                c = org[5]
            else:
                c = cmap[ch]
            put(img, x0 + dx, y0 + dy, c)


def draw_temple_citrus_crown() -> Image.Image:
    """32x16: Five whole orange fruits nest in a low straw ring with a pair of
    glossy leaves rising at the back and the braided rim exposed in front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    stw = PAL["straw"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath the low straw ring (y=12..14)
    hline(img, 2, 4, 13, pav[0])
    hline(img, 27, 29, 13, pav[0])
    hline(img, 6, 25, 14, asp[0])
    put(img, 5, 14, pav[0])
    put(img, 26, 14, pav[0])

    # 2. Back rim, outer shoulders & dark nested interior of the low oval straw ring
    cx, cy, rx, ry = 15.5, 9.2, 14.5, 4.1
    for y in range(5, 14):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - cx) / rx
                    ndy = (y + oy - cy) / ry
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, stw[0])
                elif x <= 4:
                    # Lit left curved shoulder of the straw ring
                    put(img, x, y, stw[5] if y < 9 else (stw[4] if (x + y) % 2 == 0 else stw[3]))
                elif x >= 27:
                    # Shaded right curved shoulder of the straw ring
                    put(img, x, y, stw[3] if y < 9 else (stw[2] if (x + y) % 2 == 0 else stw[1]))
                else:
                    # Deep inner straw hollow where the fruits nest
                    put(img, x, y, stw[1] if y < 8 else stw[0])

    # 3. Pair of glossy leaves rising at the back (x=8..23, y=0..5)
    # Left leaf fanning up-left (tip at (9, 0))
    left_leaf = {
        0: [(9, fol[0]), (10, fol[0]), (11, fol[0])],
        1: [(8, fol[0]), (9, grn[5]), (10, grn[5]), (11, fol[6]), (12, fol[5]), (13, fol[0])],
        2: [(8, fol[0]), (9, fol[6]), (10, grn[5]), (11, fol[5]), (12, fol[4]), (13, fol[3]), (14, fol[0])],
        3: [(9, fol[0]), (10, fol[4]), (11, fol[5]), (12, fol[2]), (13, fol[4]), (14, fol[3]), (15, fol[0])],
        4: [(11, fol[0]), (12, fol[3]), (13, fol[2]), (14, fol[3]), (15, fol[1])],
        5: [(13, fol[1]), (14, fol[2]), (15, fol[0])],
    }
    # Right leaf fanning up-right (tip at (22, 0))
    right_leaf = {
        0: [(20, fol[0]), (21, fol[0]), (22, fol[0])],
        1: [(18, fol[0]), (19, grn[5]), (20, fol[6]), (21, fol[5]), (22, fol[4]), (23, fol[0])],
        2: [(17, fol[0]), (18, fol[6]), (19, grn[5]), (20, fol[5]), (21, fol[4]), (22, fol[2]), (23, fol[0])],
        3: [(16, fol[0]), (17, fol[5]), (18, fol[4]), (19, fol[2]), (20, fol[4]), (21, fol[2]), (22, fol[0])],
        4: [(16, fol[1]), (17, fol[3]), (18, fol[2]), (19, fol[3]), (20, fol[0])],
        5: [(16, fol[0]), (17, fol[2]), (18, fol[1])],
    }
    for y, pts in left_leaf.items():
        for x, c in pts:
            put(img, x, y, c)
    for y, pts in right_leaf.items():
        for x, c in pts:
            put(img, x, y, c)

    # 4. Five whole orange fruits nesting in the straw ring (back pair, then outer & front-center)
    # Back-left and back-right whole oranges
    draw_whole_orange(img, 7, 2)
    draw_whole_orange(img, 19, 2)

    # Far-left, far-right, and front-center whole oranges
    draw_whole_orange(img, 2, 4)
    draw_whole_orange(img, 24, 4)
    draw_whole_orange(img, 13, 4)

    # 5. Braided straw rim exposed across the front (overlapping bottom 1px of front oranges so they nest in)
    for x in range(2, 30):
        if x in (2, 29):
            y_top_rim, y_bot_rim = 8, 11
        elif x in (3, 4, 27, 28):
            y_top_rim, y_bot_rim = 8, 12
        elif x in (5, 6, 25, 26):
            y_top_rim, y_bot_rim = 9, 12
        else:
            y_top_rim, y_bot_rim = 9, 13

        is_right_shaded = x >= 19
        for y in range(y_top_rim, y_bot_rim + 1):
            if y == y_bot_rim or x in (2, 29) and y == y_top_rim:
                c = stw[0]
            elif y == y_top_rim:
                # Scalloped upper braided rim edge cradling the oranges
                if x % 3 == 0:
                    c = stw[2] if not is_right_shaded else stw[1]
                else:
                    c = stw[5] if x < 14 else (stw[4] if x < 22 else stw[3])
            else:
                # Diagonal interlocking chevron straw plait across front face
                phase = (x + (y - y_top_rim)) % 3
                dy_rim = y - y_top_rim
                if not is_right_shaded:
                    if dy_rim == 1:
                        c = [stw[5], stw[4], stw[2]][phase]
                    elif dy_rim == 2:
                        c = [stw[4], stw[3], stw[1]][phase]
                    else:
                        c = [stw[3], stw[2], stw[1]][phase]
                else:
                    if dy_rim == 1:
                        c = [stw[4], stw[3], stw[1]][phase]
                    elif dy_rim == 2:
                        c = [stw[3], stw[2], stw[1]][phase]
                    else:
                        c = [stw[2], stw[1], stw[1]][phase]
            put(img, x, y, c)

    # Crisp outer rim outline pixels at left/right cheeks
    put(img, 1, 8, stw[0])
    put(img, 1, 9, stw[0])
    put(img, 1, 10, stw[0])
    put(img, 30, 8, stw[0])
    put(img, 30, 9, stw[0])
    put(img, 30, 10, stw[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-mountain-prayer-seat", (32, 32), draw_mountain_prayer_seat),
        ("fa-silver-reed-pipe-stand", (32, 48), draw_silver_reed_pipe_stand),
        ("fa-temple-citrus-crown", (32, 16), draw_temple_citrus_crown),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()