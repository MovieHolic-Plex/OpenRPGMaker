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
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, col)


def draw_shadow_band(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    sh = PAL["asphalt"]
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                put(img, x, y, sh[0])
            elif d <= 1.0:
                put(img, x, y, sh[1])


# ==============================================================================
# Sprite 1: fa-dwarven-anvil-towel-press (32x32)
# ==============================================================================
def build_anvil_towel_press() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cop = PAL["orange"]
    twl = PAL["white"]
    irn = PAL["steel"]

    # Ground contact shadow
    draw_shadow_band(img, 14.5, 29.0, 12.5, 2.0)

    # --- Squat Copper Linen Box (x=2..26, y=13..29) ---
    # 3/4 Open top rim & box interior cavity (y=13..17, x=3..25)
    hline(img, 4, 24, 13, cop[0])
    rect(img, 4, 14, 24, 17, cop[1])
    vline(img, 3, 14, 17, cop[0])
    vline(img, 25, 14, 17, cop[0])
    # Left & right 3/4 top rim bevels
    vline(img, 4, 14, 17, cop[4])
    vline(img, 5, 14, 17, cop[0])
    vline(img, 24, 14, 17, cop[2])
    vline(img, 23, 14, 17, cop[0])

    # Squat Dwarven Corner Feet (y=28..29)
    rect(img, 3, 28, 7, 29, cop[0])
    hline(img, 4, 6, 28, cop[3])
    put(img, 4, 28, cop[4])
    rect(img, 21, 28, 25, 29, cop[0])
    hline(img, 22, 24, 28, cop[2])
    put(img, 24, 28, cop[1])

    # Main Copper Front Face (x=3..25, y=19..27)
    rect(img, 3, 19, 25, 27, cop[0])
    rect(img, 4, 20, 24, 26, cop[2])

    # Left & right vertical corner pilasters
    for y in range(20, 27):
        put(img, 4, y, cop[4])
        put(img, 5, y, cop[3])
        put(img, 6, y, cop[1])
        put(img, 22, y, cop[1])
        put(img, 23, y, cop[2])
        put(img, 24, y, cop[1])
    # Pilaster rivets
    for ry in (21, 25):
        put(img, 5, ry, cop[5])
        put(img, 23, ry, cop[3])

    # Recessed front panel (x=7..21, y=20..26)
    hline(img, 7, 21, 20, cop[1])
    vline(img, 7, 20, 26, cop[1])
    for y in range(21, 26):
        for x in range(8, 21):
            shade = cop[3] if (x + y) < 35 else cop[2]
            put(img, x, y, shade)
    hline(img, 8, 21, 26, cop[4])
    vline(img, 21, 21, 26, cop[3])

    # Central dwarven diamond boss & rivets on copper panel
    rect(img, 12, 22, 16, 24, cop[1])
    hline(img, 13, 15, 22, cop[4])
    hline(img, 13, 15, 23, cop[3])
    put(img, 13, 22, cop[5])
    put(img, 14, 23, cop[5])
    put(img, 9, 23, cop[4])
    put(img, 19, 23, cop[3])

    # Upper protruding copper lip molding (x=2..26, y=18..19)
    hline(img, 3, 25, 18, cop[4])
    hline(img, 3, 9, 18, cop[5])
    hline(img, 10, 24, 18, cop[1])  # contact shadow directly under bulging towels
    put(img, 2, 18, cop[0])
    put(img, 26, 18, cop[0])
    hline(img, 2, 26, 19, cop[0])
    hline(img, 4, 10, 19, cop[2])
    hline(img, 11, 24, 19, cop[1])

    # --- Thick Folded White Towels Exposed on Lifted Right Side (x=8..25, y=11..17) ---
    # 3/4 Top surface of upper towel receding under lifted lid
    rect(img, 10, 11, 23, 12, twl[3])
    hline(img, 11, 22, 11, twl[1])  # soft cast shadow under lifted anvil plate

    # Upper thick folded white towel (x=10..24, y=12..14)
    hline(img, 11, 23, 12, twl[5])
    hline(img, 15, 22, 12, twl[6])
    hline(img, 11, 14, 12, twl[2])  # shadow near anvil pinch
    hline(img, 10, 23, 13, twl[6])
    hline(img, 10, 12, 13, twl[4])
    # Inner horizontal towel fold crease on right U-bend
    hline(img, 18, 22, 13, twl[1])
    put(img, 17, 13, twl[3])
    put(img, 23, 13, twl[5])
    hline(img, 10, 23, 14, twl[4])
    hline(img, 15, 22, 14, twl[3])
    put(img, 23, 14, twl[4])
    vline(img, 24, 12, 14, twl[0])
    put(img, 23, 11, twl[0])

    # Seam between upper and lower folded towels
    hline(img, 9, 22, 15, twl[0])
    hline(img, 11, 17, 15, twl[1])
    put(img, 23, 15, twl[5])
    put(img, 24, 15, twl[0])

    # Lower thick folded white towel (x=8..24, y=16..17)
    hline(img, 9, 23, 16, twl[6])
    hline(img, 9, 11, 16, twl[4])
    hline(img, 18, 21, 16, twl[2])  # inner fold crease
    put(img, 22, 16, twl[5])
    put(img, 23, 16, twl[5])
    hline(img, 9, 23, 17, twl[4])
    hline(img, 13, 21, 17, twl[3])
    put(img, 8, 16, twl[0])
    put(img, 8, 17, twl[0])
    vline(img, 24, 16, 17, twl[0])

    # --- Heavy Iron Anvil-Shaped Lid (Tilted up on Right / Horn Side) ---
    # Left rests on copper rim at y=16..17; right lifts to y=11..12 exposing towels
    for x in range(4, 22):
        tilt = (x - 4) // 4  # 0 on left -> 4 on right
        yb = 16 - tilt
        # Base plate flange (3px thick)
        put(img, x, yb, irn[0])
        if x in (4, 21):
            put(img, x, yb - 1, irn[0])
            put(img, x, yb - 2, irn[0])
        else:
            put(img, x, yb - 1, irn[3] if x < 12 else irn[2])
            put(img, x, yb - 2, irn[4] if x < 14 else irn[3])

        # Cinched anvil waist (x=6..19)
        if 6 <= x <= 19:
            if x in (6, 19):
                vline(img, x, yb - 5, yb - 3, irn[0])
            else:
                put(img, x, yb - 3, irn[2] if x < 13 else irn[1])
                put(img, x, yb - 4, irn[1])
                put(img, x, yb - 5, irn[1])
        elif x in (4, 5, 20, 21):
            # Outline top of base flange overhang outside waist
            put(img, x, yb - 3, irn[0])

    # Anvil Top Table (3/4 top-down plane + front vertical cheek, x=2..21)
    for x in range(2, 22):
        yt = 5 - ((x - 2) // 5)  # 5 on left heel -> 2 at horn shoulder
        tilt_b = (max(4, x) - 4) // 4
        yb_waist_top = (16 - tilt_b) - 5

        # Back edge outline
        put(img, x, yt, irn[0])

        if x == 2:
            vline(img, x, yt, yt + 6, irn[0])
            continue

        # 3/4 Top flat anvil table (4px deep: yt+1 .. yt+4)
        for dy in range(1, 5):
            col = irn[5] if (x + dy < 14) else irn[4]
            if dy == 1 and 3 <= x <= 11:
                col = irn[6]
            put(img, x, yt + dy, col)

        # Front bright bevel ridge of top table (yt+5)
        put(img, x, yt + 5, irn[5] if x < 11 else irn[3])

        # Front vertical cheek of top table
        y_cheek_end = yt + 6 if x < 6 else max(yt + 6, yb_waist_top)
        for yc in range(yt + 6, y_cheek_end + 1):
            if x < 6 and yc == y_cheek_end:
                put(img, x, yc, irn[0])  # squared heel underside outline
            elif x == 21:
                put(img, x, yc, irn[2])
            else:
                put(img, x, yc, irn[3] if x < 12 else irn[2])

    # Hardy hole & pritchel hole on the left heel of the top plane
    rect(img, 5, 7, 6, 8, irn[0])
    put(img, 7, 8, irn[6])
    put(img, 9, 7, irn[0])

    # Projecting Conical Anvil Horn (x=21..30, jutting right and lifting lid)
    horn_slices = [
        (21, 2, 9),
        (22, 2, 9),
        (23, 3, 8),
        (24, 3, 8),
        (25, 3, 7),
        (26, 4, 7),
        (27, 4, 7),
        (28, 4, 6),
        (29, 5, 6),
        (30, 5, 5),
    ]
    for hx, hy0, hy1 in horn_slices:
        if hy0 == hy1:
            put(img, hx, hy0, irn[0])
            continue
        put(img, hx, hy0, irn[0])
        put(img, hx, hy1, irn[0])
        span = hy1 - hy0 - 1
        for i in range(1, span + 1):
            yy = hy0 + i
            if i == 1:
                col = irn[6] if hx <= 24 else irn[5]
            elif i == 2 and span >= 3:
                col = irn[4]
            elif i == span:
                col = irn[1]
            else:
                col = irn[3] if hx <= 25 else irn[2]
            put(img, hx, yy, col)

    return img


# ==============================================================================
# Sprite 2: fa-dwarven-hex-lunch-carousel (32x48)
# ==============================================================================
def draw_copper_pail(img: Image.Image, x0: int, y0: int) -> None:
    """Draws a 6x7 squat copper lunch pail with domed lid, wire handle & brass clasp."""
    cop = PAL["orange"]
    stl = PAL["steel"]
    brs = PAL["yellow"]

    # Tiny wire bail handle on top (y0)
    put(img, x0 + 2, y0, stl[5])
    put(img, x0 + 3, y0, stl[3])
    put(img, x0 + 1, y0 + 1, cop[0])
    put(img, x0 + 4, y0 + 1, cop[0])

    # Domed copper lid crown (y0+1)
    put(img, x0 + 2, y0 + 1, cop[5])
    put(img, x0 + 3, y0 + 1, cop[4])

    # Lid rim overhang (y0+2)
    row_lid = [cop[0], cop[5], cop[4], cop[3], cop[1], cop[0]]
    for dx, c in enumerate(row_lid):
        put(img, x0 + dx, y0 + 2, c)

    # Dark lid seam + gleaming brass latch (y0+3)
    row_seam = [cop[0], cop[2], brs[5], cop[1], cop[1], cop[0]]
    for dx, c in enumerate(row_seam):
        put(img, x0 + dx, y0 + 3, c)

    # Squat cylindrical copper belly (y0+4..y0+5)
    row_b1 = [cop[0], cop[4], cop[5], cop[3], cop[2], cop[0]]
    row_b2 = [cop[0], cop[3], cop[4], cop[2], cop[1], cop[0]]
    for dx in range(6):
        put(img, x0 + dx, y0 + 4, row_b1[dx])
        put(img, x0 + dx, y0 + 5, row_b2[dx])

    # Rounded base (y0+6)
    put(img, x0 + 1, y0 + 6, cop[0])
    put(img, x0 + 2, y0 + 6, cop[1])
    put(img, x0 + 3, y0 + 6, cop[1])
    put(img, x0 + 4, y0 + 6, cop[0])


def draw_hex_shelf(img: Image.Image, y0: int, open_front_center: bool) -> None:
    """Draws a broad 28px-wide hexagonal shelf with 2px front rim & deep rim notches."""
    kw = PAL["kawara"]

    # Exact row spans (dx0..dx1) for 12px-deep 3/4 top-down hexagon (x=2..29)
    spans = [
        (9, 22),   # dy=0 (back flat edge)
        (8, 23),   # dy=1
        (6, 25),   # dy=2
        (5, 26),   # dy=3
        (4, 27),   # dy=4
        (3, 28),   # dy=5
        (2, 29),   # dy=6 (widest left/right vertices)
        (3, 28),   # dy=7
        (5, 26),   # dy=8
        (6, 25),   # dy=9
        (8, 23),   # dy=10
        (9, 22),   # dy=11 (front flat edge)
    ]

    # Track lowest top-plane y per column for front 2px vertical rim
    front_y = {}

    for dy, (x1, x2) in enumerate(spans):
        y = y0 + dy
        for x in range(x1, x2 + 1):
            front_y[x] = y
            if dy == 0 or x == x1 or x == x2:
                put(img, x, y, kw[0])
            else:
                # Top plane shading: top-left lit, right-bottom deeper
                if x + dy * 1.4 < 19:
                    col = kw[5] if (dy <= 2 and x < 15) else kw[4]
                elif x + dy * 1.2 < 27:
                    col = kw[3]
                else:
                    col = kw[2]
                put(img, x, y, col)

    # Subtle radial structural ribs from center hub (15.5, y0+5.5) to hex corners
    draw = ImageDraw.Draw(img)
    cx, cy = 15, y0 + 6
    for vx, vy in [(9, y0 + 1), (22, y0 + 1), (3, y0 + 6), (28, y0 + 6), (9, y0 + 10), (22, y0 + 10)]:
        draw.line([(cx, cy), (vx, vy)], fill=kw[2])

    # Re-enforce back & side 1px dark rim outline
    hline(img, 9, 22, y0, kw[0])
    for dy in range(1, 7):
        x1, x2 = spans[dy]
        put(img, x1, y0 + dy, kw[0])
        put(img, x2, y0 + dy, kw[0])

    # Front top bevel highlight along front 3 edges
    for x, yf in front_y.items():
        if 2 < x < 29:
            put(img, x, yf, kw[5] if x < 12 else (kw[4] if x <= 21 else kw[2]))

    # 2px Front vertical rim thickness + bottom outline
    for x, yf in front_y.items():
        if x in (2, 29):
            put(img, x, yf + 1, kw[0])
            put(img, x, yf + 2, kw[0])
        else:
            if x < 9:
                rcol = kw[4]
            elif x <= 22:
                rcol = kw[3]
            else:
                rcol = kw[1]
            put(img, x, yf + 1, rcol)
            put(img, x, yf + 2, kw[0])

    # --- Carve Deep Notches along the Hexagonal Rim ---
    # 1. Back-left & back-right notch collars (wrapping back pails)
    rect(img, 4, y0 + 1, 10, y0 + 3, kw[0])
    rect(img, 5, y0 + 2, 9, y0 + 3, kw[1])
    rect(img, 21, y0 + 1, 27, y0 + 3, kw[0])
    rect(img, 22, y0 + 2, 26, y0 + 3, kw[1])

    # 2. Front-left deep notch pocket (x=3..9, leaving left vertex x=2 & corner lobe x=9..11 intact)
    rect(img, 3, y0 + 6, 9, y0 + 9, kw[0])
    rect(img, 4, y0 + 7, 8, y0 + 9, kw[1])
    for x in range(4, 9):
        for yy in range(y0 + 9, y0 + 13):
            if yy > y0 + 9:
                put(img, x, yy, TRANSPARENT)

    # 3. Front-right deep notch pocket (x=22..28, leaving right vertex x=29 & corner lobe x=20..22 intact)
    rect(img, 22, y0 + 6, 28, y0 + 9, kw[0])
    rect(img, 23, y0 + 7, 27, y0 + 9, kw[1])
    for x in range(23, 28):
        for yy in range(y0 + 9, y0 + 13):
            if yy > y0 + 9:
                put(img, x, yy, TRANSPARENT)

    # 4. Front-center deep U-notch (x=12..19, cut 4px inward into front flat edge)
    for x in range(13, 19):
        for yy in range(y0 + 8, y0 + 14):
            put(img, x, yy, TRANSPARENT)
    hline(img, 12, 19, y0 + 7, kw[0])
    hline(img, 13, 18, y0 + 8, kw[2] if open_front_center else kw[1])
    hline(img, 13, 18, y0 + 9, kw[0])
    vline(img, 12, y0 + 7, y0 + 13, kw[0])
    vline(img, 19, y0 + 7, y0 + 13, kw[0])


def build_hex_lunch_carousel() -> Image.Image:
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    stn = PAL["stone"]
    stl = PAL["steel"]

    # Ground contact shadow
    draw_shadow_band(img, 15.5, 45.0, 10.5, 2.0)

    # --- Heavy Carved Stone Foot (x=7..24, y=38..45) ---
    # Top hexagonal stone bevel (y=38..40)
    hline(img, 10, 21, 38, stn[0])
    hline(img, 9, 22, 39, stn[5])
    hline(img, 10, 15, 39, stn[6])
    put(img, 8, 39, stn[0])
    put(img, 23, 39, stn[0])
    hline(img, 8, 23, 40, stn[4])
    hline(img, 8, 13, 40, stn[5])
    put(img, 7, 40, stn[0])
    put(img, 24, 40, stn[0])

    # Stepped carved front stone facets (y=41..45)
    rect(img, 7, 41, 24, 44, stn[3])
    vline(img, 7, 41, 44, stn[0])
    vline(img, 24, 41, 44, stn[0])
    # Angled left stone facet (lit)
    rect(img, 8, 41, 10, 44, stn[5])
    vline(img, 11, 41, 44, stn[2])
    # Center stone block with carved dwarven vertical groove
    rect(img, 12, 41, 19, 44, stn[4])
    hline(img, 12, 19, 41, stn[5])
    vline(img, 15, 42, 43, stn[2])
    vline(img, 16, 42, 43, stn[5])
    vline(img, 20, 41, 44, stn[1])
    # Angled right stone facet (shaded)
    rect(img, 21, 41, 23, 44, stn[2])
    vline(img, 23, 41, 44, stn[1])
    # Bottom outline of stone foot
    hline(img, 7, 10, 44, stn[0])
    hline(img, 21, 24, 44, stn[0])
    hline(img, 10, 21, 45, stn[0])

    # Base iron bearing socket on stone foot (x=12..19, y=37..39)
    rect(img, 12, 38, 19, 39, stl[0])
    hline(img, 13, 18, 38, stl[4])
    put(img, 14, 38, stl[5])

    # Lower iron spindle segment into stone foot
    for y in range(34, 38):
        put(img, 14, y, stl[0])
        put(img, 15, y, stl[5])
        put(img, 16, y, stl[3])
        put(img, 17, y, stl[0])

    # --- Lower Carousel Tier (y0 = 23) ---
    # Back-left & back-right pails seated in back rim notches
    draw_copper_pail(img, 5, 20)
    draw_copper_pail(img, 21, 20)

    # Lower broad hexagonal shelf
    draw_hex_shelf(img, 23, open_front_center=False)

    # Lower spindle hub flange on shelf center (x=12..19, y=27..29)
    rect(img, 12, 27, 19, 29, stl[0])
    hline(img, 13, 18, 27, stl[5])
    hline(img, 13, 18, 28, stl[3])
    put(img, 14, 28, stl[5])

    # Lower front-row pails seated snugly inside deep front notches
    draw_copper_pail(img, 3, 27)    # Lower Front-Left notch
    draw_copper_pail(img, 23, 27)   # Lower Front-Right notch
    draw_copper_pail(img, 13, 30)   # Lower Front-Center deep notch

    # --- Central Iron Spindle Between Shelves (x=14..17, y=15..27) ---
    for y in range(15, 27):
        put(img, 14, y, stl[0])
        put(img, 15, y, stl[5] if y > 18 else stl[3])
        put(img, 16, y, stl[3] if y > 18 else stl[2])
        put(img, 17, y, stl[0])
    # Turned iron mid-collar ring at y=22..23
    rect(img, 13, 22, 18, 23, stl[0])
    hline(img, 14, 17, 22, stl[5])
    put(img, 15, 22, stl[6])
    hline(img, 14, 17, 23, stl[2])

    # --- Upper Carousel Tier (y0 = 6) ---
    # Back-left & back-right pails seated in upper back rim notches
    draw_copper_pail(img, 5, 3)
    draw_copper_pail(img, 21, 3)

    # Upper broad hexagonal shelf (front-center deep notch left open to showcase notch + spindle)
    draw_hex_shelf(img, 6, open_front_center=True)

    # Re-draw spindle passing visibly behind/through upper open notch gap if clipped
    for y in range(16, 20):
        put(img, 14, y, stl[0])
        put(img, 15, y, stl[4])
        put(img, 16, y, stl[2])
        put(img, 17, y, stl[0])

    # Upper spindle hub collar & turned finial cap (y=1..12)
    rect(img, 12, 10, 19, 12, stl[0])
    hline(img, 13, 18, 10, stl[5])
    hline(img, 13, 18, 11, stl[3])
    put(img, 14, 11, stl[6])

    for y in range(5, 10):
        put(img, 14, y, stl[0])
        put(img, 15, y, stl[5])
        put(img, 16, y, stl[3])
        put(img, 17, y, stl[0])

    # Forged top spindle ring finial (x=13..18, y=1..5)
    hline(img, 14, 17, 1, stl[0])
    rect(img, 13, 2, 18, 4, stl[0])
    put(img, 14, 2, stl[6])
    put(img, 15, 2, stl[5])
    put(img, 16, 2, stl[4])
    put(img, 17, 2, stl[2])
    put(img, 14, 3, stl[5])
    put(img, 17, 3, stl[3])
    hline(img, 14, 17, 4, stl[4])

    # Upper front-left & front-right copper pails seated in deep rim notches
    draw_copper_pail(img, 3, 10)
    draw_copper_pail(img, 23, 10)

    return img


# ==============================================================================
# Sprite 3: fa-dwarven-minecart-pedal-car (48x32)
# ==============================================================================
def draw_solid_brass_wheel(img: Image.Image, x0: int, y0: int, size: int) -> None:
    """Draws a solid turned brass disc wheel (size 9 or 10) with flange & iron axle cap."""
    brs = PAL["yellow"]
    stl = PAL["steel"]
    cx = (size - 1) / 2.0
    cy = (size - 1) / 2.0
    r_sq = 17.0 if size == 9 else 23.0

    inside = set()
    for dy in range(size):
        for dx in range(size):
            if (dx - cx) ** 2 + (dy - cy) ** 2 <= r_sq:
                inside.add((dx, dy))

    for dx, dy in inside:
        is_edge = any(
            (dx + nx, dy + ny) not in inside
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            col = brs[0]
        else:
            is_flange = any(
                (dx + nx, dy + ny) not in inside
                for nx, ny in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1))
            )
            rel_x, rel_y = dx - cx, dy - cy
            if is_flange:
                if rel_x + rel_y < -1.0:
                    col = brs[5]
                elif rel_x + rel_y < 1.5:
                    col = brs[4]
                else:
                    col = brs[2]
            else:
                # Solid turned brass disc face (no spoke cutouts)
                if rel_x + rel_y < -1.2:
                    col = brs[1]  # recessed turn groove shadow under top-left flange
                elif abs(rel_x - rel_y) < 1.1:
                    col = brs[4]  # metallic sheen across solid disc
                elif rel_x + rel_y > 1.5:
                    col = brs[2]
                else:
                    col = brs[3]
        put(img, x0 + dx, y0 + dy, col)

    # Central iron axle pin
    ax = int(math.floor(cx))
    ay = int(math.floor(cy))
    if size == 10:
        put(img, x0 + ax, y0 + ay, stl[5])
        put(img, x0 + ax + 1, y0 + ay, stl[3])
        put(img, x0 + ax, y0 + ay + 1, stl[2])
        put(img, x0 + ax + 1, y0 + ay + 1, stl[0])
    else:
        put(img, x0 + ax, y0 + ay, stl[5])
        put(img, x0 + ax + 1, y0 + ay, stl[1])


def build_minecart_pedal_car() -> Image.Image:
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    red = PAL["red"]
    stl = PAL["steel"]
    kur = PAL["kuro"]
    brs = PAL["yellow"]
    ash = PAL["asphalt"]

    # Ground contact shadows (under far wheels, near wheels, and cart belly)
    draw_shadow_band(img, 24.5, 28.5, 18.5, 2.0)
    rect(img, 5, 20, 36, 22, ash[1])
    rect(img, 8, 21, 38, 25, ash[0])

    # --- 1. Far-Side Solid Brass Wheels (9x9, clearly visible!) ---
    # Far-front wheel protrudes left of nose (x=3..8) & above far nose rail (y=12..15)
    draw_solid_brass_wheel(img, 3, 12, 9)
    # Far-rear wheel rises 4px above low far waist rail (x=25..33, y=12..15) ahead of seat backrest
    draw_solid_brass_wheel(img, 25, 12, 9)

    # --- 2. Open Front Footwell & Far Red Iron Wall (3/4 Top-Down Interior) ---
    # Far red rail top at y=16 along x=9..34, flaring up at rear seat tub x=35..40 to y=13
    hline(img, 9, 34, 16, red[0])
    hline(img, 9, 34, 17, red[4])
    hline(img, 35, 40, 13, red[0])
    rect(img, 35, 14, 40, 17, red[3])
    put(img, 34, 15, red[0])
    put(img, 35, 14, red[4])

    # Recessed dark iron open front footwell floor (x=10..31, y=18..22)
    draw = ImageDraw.Draw(img)
    draw.polygon([(10, 18), (30, 18), (33, 21), (13, 21)], fill=kur[1])
    hline(img, 11, 28, 19, kur[2])
    hline(img, 13, 29, 20, kur[1])
    # Floorplate tread ribs
    for tx in (15, 20, 24, 27):
        put(img, tx, 19, kur[3])
        put(img, tx + 1, 20, kur[2])

    # Twin brass pedal pads & cranks inside open front footwell
    # Far pedal
    put(img, 12, 18, stl[3])
    rect(img, 13, 17, 14, 18, brs[4])
    put(img, 13, 17, brs[5])
    # Near pedal
    put(img, 14, 20, stl[3])
    rect(img, 15, 19, 16, 20, brs[4])
    put(img, 15, 19, brs[5])

    # Steering column floor mount collar inside footwell
    rect(img, 18, 18, 21, 20, stl[0])
    hline(img, 19, 20, 19, stl[4])

    # --- 3. Scooped Driving Seat in Rear Tub (x=28..42, y=10..20) ---
    # Sculpted dark gunmetal/charcoal bucket seat contrasting sharply against red body
    # High curved backrest shell (x=35..42, y=10..19)
    hline(img, 36, 40, 10, kur[0])
    put(img, 35, 11, kur[0])
    put(img, 41, 11, kur[0])
    vline(img, 42, 12, 17, kur[0])
    # Inner concave backrest face catching top-left light
    rect(img, 36, 11, 41, 18, kur[3])
    rect(img, 36, 11, 38, 16, kur[5])
    vline(img, 37, 11, 15, kur[6])  # bright inner scoop highlight
    vline(img, 35, 12, 16, kur[0])
    # Outer curved rear shell of seat
    vline(img, 40, 11, 17, kur[2])
    vline(img, 41, 12, 17, kur[1])

    # Low concave scooped seat cushion pan dipping down at x=28..36, y=17..20
    hline(img, 29, 34, 17, kur[0])
    hline(img, 29, 35, 18, kur[4])
    put(img, 28, 18, kur[0])
    put(img, 28, 19, kur[0])
    hline(img, 29, 36, 19, kur[5])  # upturned front thigh bolster
    hline(img, 32, 36, 19, kur[2])  # deep concave seat pocket
    hline(img, 29, 37, 20, kur[2])
    # Near cheek bolster wrapping smoothly from backrest down into seat pan
    put(img, 37, 15, kur[5])
    put(img, 38, 14, kur[5])
    hline(img, 36, 39, 16, kur[4])
    hline(img, 35, 39, 17, kur[3])

    # --- 4. Red Iron Cart Body (Angled Front Nose + Low Footwell Side + Flared Rear Tub) ---
    # Angled 3/4 Front Nose Plate (connecting Far-Front x=9,y=16..20 to Near-Front x=13,y=20..25)
    vline(img, 9, 16, 21, red[0])
    for i in range(4):
        nx = 10 + i
        ny_top = 17 + i
        put(img, nx, ny_top, red[5])  # lit top-left nose rim bevel
        for yy in range(ny_top + 1, ny_top + 5):
            put(img, nx, yy, red[4] if i < 2 else red[3])
        put(img, nx, ny_top + 5, stl[0])

    # Heavy forged iron front bumper bar across angled nose
    draw.line([(9, 20), (13, 24)], fill=stl[4])
    draw.line([(9, 21), (13, 25)], fill=stl[0])
    put(img, 10, 20, stl[5])

    # Near Side Red Iron Wall:
    # Low cut-down open footwell rail (x=13..31, top at y=20..21) flaring up to rear minecart tub (x=32..44, top at y=15)
    def near_top_y(x: int) -> int:
        if x <= 30:
            return 20
        elif x == 31:
            return 19
        elif x == 32:
            return 18
        elif x == 33:
            return 17
        elif x == 34:
            return 16
        else:
            return 15

    for x in range(13, 45):
        yt = near_top_y(x)
        # Tapered minecart tail slope on far right (x=43..44)
        yb = 25 if x <= 42 else (23 if x == 43 else 19)
        if yt > yb:
            continue

        # Rolled top rim lip
        if x == 44:
            vline(img, x, yt, yb, red[0])
            continue
        put(img, x, yt, red[0] if x >= 43 else red[5])
        if yt + 1 <= yb:
            put(img, x, yt + 1, red[4] if x < 36 else red[3])

        # Vertical red iron body plate
        for y in range(yt + 2, yb):
            if x >= 41 or y >= 23:
                col = red[2]
            else:
                col = red[3]
            put(img, x, y, col)

        # Heavy dark steel lower chassis beam & bottom outline (y=24..25)
        if x <= 42:
            put(img, x, 24, stl[2] if x < 35 else stl[1])
            put(img, x, 25, stl[0])
        elif x == 43:
            put(img, x, 22, red[1])
            put(img, x, 23, red[0])

    # Rear top rim bridge connecting Far-Rear (40, 13) to Near-Rear (44, 15)
    draw.line([(40, 13), (44, 15)], fill=red[0])
    draw.line([(40, 14), (43, 15)], fill=red[4])

    # Dwarven vertical iron strap ribs & rivets on red side plates
    for sx in (22, 31, 38):
        yt = near_top_y(sx)
        vline(img, sx, yt + 1, 23, red[1])
        put(img, sx + 1, yt + 2, red[5])
        put(img, sx + 1, 22, red[4])
    for rx in (15, 25, 35, 41):
        put(img, rx, near_top_y(rx) + 2, red[5])

    # --- 5. Broad T-Shaped Steering Bar Rising Above Open Front Footwell ---
    # Steep iron steering column rising out of open footwell (19,19) up to T-neck (15,5)
    for y in range(5, 20):
        # Smooth column x center leaning slightly forward
        xc = 15 + (y - 5) * 4 // 14
        put(img, xc - 1, y, stl[0])
        put(img, xc, y, stl[5] if y < 15 else stl[4])
        put(img, xc + 1, y, stl[2])
        put(img, xc + 2, y, stl[0])

    # Broad 3/4-perspective T-crossbar spanning across width of footwell: (8,2) -> (15,5) -> (22,9)
    # Clean 2:1 pixel slope so every step is razor-sharp
    for x in range(9, 22):
        yc = 2 + (x - 9) // 2
        put(img, x, yc - 1, stl[0])
        put(img, x, yc, stl[6] if x < 15 else stl[5])
        put(img, x, yc + 1, stl[3])
        put(img, x, yc + 2, stl[0])

    # Center forged T-junction collar lug at (14..16, 4..7)
    rect(img, 14, 4, 17, 7, stl[0])
    rect(img, 15, 5, 16, 6, stl[4])
    put(img, 15, 5, brs[5])  # brass center pin

    # Left & Right chunky turned brass handlebar grips on ends of T-bar
    # Far-left grip (x=7..10, y=1..4)
    rect(img, 7, 1, 10, 3, brs[0])
    put(img, 8, 1, brs[0])
    put(img, 8, 2, brs[5])
    put(img, 9, 2, brs[4])
    put(img, 7, 2, brs[0])
    hline(img, 8, 9, 3, brs[2])
    hline(img, 7, 10, 4, brs[0])

    # Near-right grip (x=20..23, y=7..10)
    rect(img, 20, 7, 23, 10, brs[0])
    put(img, 21, 8, brs[5])
    put(img, 22, 8, brs[4])
    put(img, 21, 9, brs[3])
    put(img, 22, 9, brs[2])

    # --- 6. Foreground Near-Side Solid Brass Wheels (10x10) ---
    draw_solid_brass_wheel(img, 11, 19, 10)
    draw_solid_brass_wheel(img, 33, 19, 10)

    return img


# ==============================================================================
# Strict Validation & Output Entrypoint
# ==============================================================================
def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-anvil-towel-press", (32, 32), build_anvil_towel_press()),
        ("fa-dwarven-hex-lunch-carousel", (32, 48), build_hex_lunch_carousel()),
        ("fa-dwarven-minecart-pedal-car", (48, 32), build_minecart_pedal_car()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()