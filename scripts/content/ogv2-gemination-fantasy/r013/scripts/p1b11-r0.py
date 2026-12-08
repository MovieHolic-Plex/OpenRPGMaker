import os
import sys
import math
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def validate_sprite(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: invalid palette color {(r, g, b)} at ({x}, {y})")


def make_rolled_turf():
    """
    fa-garden-rolled-turf: 32x16 px
    A thick roll of cut turf trails a short green flap along the soil,
    with alternating bands of grass and dark earth forming a spiral on the exposed end.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fol = RAMP["foliage"]
    sol = RAMP["soil"]
    ink = RAMP["ink"]
    strw = RAMP["straw"]

    # Soft opaque contact shadow on the ground underneath roll + trailing flap
    hline(img, 3, 29, 14, ink[0])
    hline(img, 5, 28, 15, ink[0])
    hline(img, 20, 30, 13, ink[0])

    # Trailing green turf flap (right side x=19..30, y=9..14)
    # 3/4 view: visible top grassy mat + thick dark earth cut underside along front/right edge
    flap_rows = [
        (8, 19, 27),
        (9, 19, 29),
        (10, 19, 30),
        (11, 18, 30),
        (12, 18, 29),
        (13, 18, 28),
        (14, 19, 26),
    ]
    for y, x0, x1 in flap_rows:
        for x in range(x0, x1 + 1):
            if y == 8:
                put(img, x, y, fol[1] if x > 24 else fol[0])
            elif y in (9, 10):
                # Top grass plane of trailing flap
                if x == x1:
                    put(img, x, y, fol[1])
                elif (x + y) % 3 == 0:
                    put(img, x, y, fol[5])
                elif y == 9 and x < 26:
                    put(img, x, y, fol[4])
                else:
                    put(img, x, y, fol[3])
            elif y == 11:
                # Grass lip overhanging soil cut
                if x == x1:
                    put(img, x, y, sol[0])
                elif x % 2 == 0:
                    put(img, x, y, fol[3])
                else:
                    put(img, x, y, fol[2])
            elif y in (12, 13):
                # Exposed cut soil front thickness of the flap
                if x == x1 or y == 13 and x > 26:
                    put(img, x, y, sol[0])
                elif y == 12:
                    put(img, x, y, sol[3] if (x % 3 == 0) else sol[2])
                else:
                    put(img, x, y, sol[1])
            elif y == 14:
                put(img, x, y, sol[0])

    # Small pale root specks in the flap's soil edge
    put(img, 22, 12, strw[3])
    put(img, 26, 12, sol[4])
    put(img, 24, 13, sol[2])

    # Main cylindrical turf roll body extending from left spiral end (x=2..10) to right end (x=11..22)
    # Rolled grass outer wrap (grass faces outward or soil faces outward? Cut turf rolls usually roll grass-in or grass-out;
    # "trailing a short green flap along the soil" -> flap has grass on top, soil underneath, so as it rolls up onto the flap,
    # the outer cylinder surface shows rich dark soil with fibrous roots OR lush grass! Wait: if grass is on top of the flap
    # and the roll sits on the left rolling rightward to unroll, grass is on the INSIDE of the curl and soil backing is outside,
    # OR if rolling from the left onto the flap, grass wraps over the top! Making the outer cylinder lush green grass with
    # an exposed cut edge seam gives unmistakable readability as a "roll of cut turf"!)
    # Let's make the outer cylinder rich textured grass (top lit fol[5..6], front shaded fol[2..4]) with a visible soil seam
    # where the roll meets the trailing flap, and a crystal-clear grass+earth spiral on the left exposed end!

    for x in range(7, 22):
        # Slight perspective taper / cylinder contour across x
        y_top = 1 if x < 18 else 2
        y_bot = 13 if x < 20 else 12
        if x == 21:
            y_top, y_bot = 3, 11

        for y in range(y_top, y_bot + 1):
            # Right circular cap outline of cylinder
            if x == 21 or (x == 20 and (y <= 2 or y >= 12)):
                put(img, x, y, fol[0])
                continue
            if y == y_top:
                put(img, x, y, fol[0])
            elif y == y_bot:
                put(img, x, y, fol[0])
            elif y == y_top + 1:
                put(img, x, y, fol[5] if (x % 3 != 0) else fol[6])
            elif y in (y_top + 2, y_top + 3):
                # Top-left lit top plane of cylinder (35% of height)
                if (x + y) % 4 == 0:
                    put(img, x, y, fol[6])
                elif (x * 3 + y) % 5 == 0:
                    put(img, x, y, fol[4])
                else:
                    put(img, x, y, fol[5])
            elif y in (y_top + 4, y_top + 5):
                # Upper-front transition grass blades
                put(img, x, y, fol[4] if (x + y) % 2 == 0 else fol[3])
            elif y in (y_top + 6, y_top + 7, y_top + 8):
                # Front face of turf roll
                put(img, x, y, fol[3] if (x * 2 + y) % 3 == 0 else fol[2])
            else:
                # Underside / lower shadow of cylinder
                put(img, x, y, fol[1])

    # Soil backing seam along bottom-right where cylinder unrolls into the trailing flap
    hline(img, 12, 20, 12, sol[2])
    hline(img, 11, 19, 13, sol[1])
    hline(img, 11, 18, 14, sol[0])
    put(img, 15, 12, strw[2])
    put(img, 18, 12, sol[3])

    # Grass blade texture tuft notches along cylinder top silhouette & surface
    for tx in (9, 12, 15, 17):
        put(img, tx, 2, fol[6])
        put(img, tx + 1, 4, fol[6])
    for tx in (10, 14, 18):
        put(img, tx, 8, fol[4])
        put(img, tx + 1, 10, fol[1])

    # Exposed left end face (x=1..10, y=1..14): elliptical cross-section showing alternating spiral bands
    # of bright green grass and dark rich earth!
    cx, cy = 6.0, 7.5
    rx, ry = 5.0, 6.3
    for y in range(1, 15):
        for x in range(1, 12):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.08:
                dist = math.sqrt(d2)
                if dist >= 0.87:
                    # Outer rim outline of the exposed end (dark soil / dark foliage)
                    if y < 6 and x < 7:
                        put(img, x, y, fol[1])
                    else:
                        put(img, x, y, sol[0])
                else:
                    # Spiral equation: angle + radial distance controls alternating grass & soil layers
                    ang = math.atan2(y - cy, x - cx)  # -pi..pi
                    # Normalize angle 0..1 and wind 1.8 turns outward
                    u = (ang / (2.0 * math.pi)) + 0.5
                    spiral_phase = (dist * 2.6 + u) % 1.0
                    top_left_lit = (x <= 6 and y <= 7)
                    if spiral_phase < 0.48:
                        # Grass layer inside spiral
                        if dist < 0.24:
                            put(img, x, y, fol[5])
                        elif top_left_lit:
                            put(img, x, y, fol[5] if spiral_phase < 0.25 else fol[4])
                        else:
                            put(img, x, y, fol[4] if spiral_phase < 0.25 else fol[3])
                    else:
                        # Dark earth layer inside spiral
                        if dist < 0.24:
                            put(img, x, y, sol[1])
                        elif top_left_lit:
                            put(img, x, y, sol[3] if spiral_phase < 0.72 else sol[2])
                        else:
                            put(img, x, y, sol[2] if spiral_phase < 0.72 else sol[1])

    # Hand-tune the spiral pixels on the exposed end (x=2..9, y=2..13) so the spiral reads crisply at 1x!
    # Outer ring inside outline: grass band wrapping into soil band
    spiral_pixels = [
        # Center core (tight soil center + bright green inner leaf)
        (6, 7, sol[1]), (6, 8, sol[0]),
        (5, 7, fol[5]), (5, 8, fol[4]), (6, 6, fol[5]), (7, 7, fol[4]),
        # First turn of dark earth wrapping right, bottom, left, top
        (7, 6, sol[2]), (8, 7, sol[2]), (8, 8, sol[1]), (7, 9, sol[1]),
        (6, 9, sol[1]), (5, 9, sol[2]), (4, 8, sol[2]), (4, 7, sol[2]),
        (4, 6, sol[3]), (5, 5, sol[3]), (6, 5, sol[2]), (7, 5, sol[2]),
        # Next turn of bright grass wrapping around the earth band
        (8, 5, fol[5]), (9, 6, fol[4]), (9, 7, fol[4]), (9, 8, fol[3]),
        (9, 9, fol[3]), (8, 10, fol[3]), (7, 11, fol[3]), (6, 11, fol[3]),
        (5, 11, fol[4]), (4, 10, fol[4]), (3, 9, fol[4]), (3, 8, fol[5]),
        (3, 7, fol[5]), (3, 6, fol[5]), (3, 5, fol[6]), (4, 4, fol[6]),
        (5, 3, fol[6]), (6, 3, fol[5]), (7, 3, fol[5]), (8, 4, fol[5]),
        # Outer dark earth band backing the turf before the outer rim
        (4, 5, sol[3]), (5, 4, sol[3]), (6, 4, sol[2]), (7, 4, sol[2]),
        (8, 6, sol[2]), (8, 9, sol[1]), (7, 10, sol[1]), (6, 10, sol[1]),
        (5, 10, sol[2]), (4, 9, sol[2]),
        # Outer soil underside feeding directly into the flap seam at bottom-right of face
        (9, 10, sol[2]), (9, 11, sol[1]), (8, 12, sol[1]), (7, 12, sol[2]),
        (6, 12, sol[2]), (5, 12, sol[1]), (10, 11, sol[2]), (10, 12, sol[1]),
    ]
    for px, py, col in spiral_pixels:
        put(img, px, py, col)

    # Clean dark material-matched outline around left end cap so silhouette is super crisp
    cap_outline = [
        (5, 1, fol[0]), (6, 1, fol[0]), (7, 1, fol[0]),
        (3, 2, fol[0]), (4, 2, fol[0]), (8, 2, fol[0]),
        (2, 3, fol[0]), (9, 3, fol[1]),
        (2, 4, fol[0]), (1, 5, fol[0]), (1, 6, fol[0]), (1, 7, sol[0]),
        (1, 8, sol[0]), (1, 9, sol[0]), (2, 10, sol[0]), (2, 11, sol[0]),
        (3, 12, sol[0]), (4, 13, sol[0]), (5, 13, sol[0]), (6, 13, sol[0]),
        (7, 13, sol[0]), (8, 13, sol[0]), (9, 12, sol[0]), (10, 10, fol[1]),
        (10, 9, fol[1]), (10, 8, fol[1]), (10, 7, fol[1]), (10, 6, fol[1]),
        (10, 5, fol[1]), (9, 4, fol[1]),
    ]
    for px, py, col in cap_outline:
        put(img, px, py, col)

    return img


def make_layered_cabbage():
    """
    fa-garden-layered-cabbage: 16x16 px
    A single plum-purple cabbage head sits tight against the ground,
    with overlapping scalloped leaves and one pale forked vein across the broad front leaf.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    pnk = RAMP["pink"]       # ["#3c1c38","#6a3050","#984c6a","#c47088","#e09aa8","#f4c8cc"]
    rft = RAMP["rooftile"]   # ["#2b203f","#562945","#7a3440",...]
    ink = RAMP["ink"]        # ["#1a1226","#2b203f","#3d2f52"]
    kin = RAMP["kinari"]     # pale warm vein shades

    # Ground contact shadow (tight against ground at y=14..15)
    hline(img, 3, 12, 15, ink[0])
    hline(img, 2, 13, 14, ink[0])

    # Outer base wrapper leaves hugging the ground (wide scalloped plum skirt, y=9..14, x=1..14)
    # Left outer scalloped leaf (x=1..5, y=6..13)
    left_leaf = [
        (2, 6, pnk[0]), (3, 5, pnk[0]),
        (1, 7, pnk[0]), (2, 7, pnk[3]), (3, 7, pnk[3]),
        (1, 8, pnk[0]), (2, 8, pnk[3]), (3, 8, pnk[2]),
        (1, 9, pnk[0]), (2, 9, pnk[2]), (3, 9, pnk[2]),
        (1, 10, pnk[0]), (2, 10, pnk[3]), (3, 10, pnk[2]),
        (1, 11, pnk[0]), (2, 11, pnk[2]), (3, 11, pnk[1]),
        (2, 12, pnk[0]), (3, 12, pnk[1]), (4, 12, rft[1]),
        (2, 13, ink[1]), (3, 13, pnk[0]), (4, 13, pnk[0]),
    ]
    for x, y, c in left_leaf:
        put(img, x, y, c)

    # Right outer scalloped leaf (shaded side, x=11..14, y=6..13)
    right_leaf = [
        (12, 5, pnk[0]), (13, 6, pnk[0]),
        (12, 7, pnk[2]), (13, 7, pnk[1]), (14, 7, pnk[0]),
        (12, 8, pnk[1]), (13, 8, pnk[1]), (14, 8, pnk[0]),
        (12, 9, pnk[1]), (13, 9, rft[1]), (14, 9, pnk[0]),
        (12, 10, pnk[2]), (13, 10, pnk[1]), (14, 10, pnk[0]),
        (12, 11, pnk[1]), (13, 11, rft[1]), (14, 11, pnk[0]),
        (11, 12, rft[1]), (12, 12, rft[1]), (13, 12, pnk[0]),
        (11, 13, pnk[0]), (12, 13, pnk[0]), (13, 13, ink[1]),
    ]
    for x, y, c in right_leaf:
        put(img, x, y, c)

    # Central cabbage dome (x=3..12, y=1..13)
    # 3/4 top-down: y=1..6 shows tightly curled overlapping crown leaves (top plane ~38% of height),
    # y=7..14 shows the broad front overlapping leaf cupping the head with scalloped top lip and pale forked vein.
    for y in range(2, 14):
        for x in range(3, 13):
            if y == 2 and (x < 5 or x > 10):
                continue
            if y == 3 and (x < 4 or x > 11):
                continue
            # Base fill according to top-left lighting
            if y <= 5:
                put(img, x, y, pnk[3] if x <= 8 else pnk[2])
            elif y <= 9:
                put(img, x, y, pnk[2] if x <= 8 else pnk[1])
            else:
                put(img, x, y, pnk[1] if x <= 8 else rft[1])

    # Top scalloped silhouette outline (y=1..3)
    top_outline = [
        (5, 1, pnk[0]), (6, 1, pnk[0]), (7, 1, pnk[0]), (9, 1, pnk[0]), (10, 1, pnk[0]),
        (4, 2, pnk[0]), (8, 2, pnk[1]), (11, 2, pnk[0]),
        (3, 3, pnk[0]), (12, 3, pnk[0]),
        (2, 4, pnk[0]), (13, 4, pnk[0]),
        (2, 5, pnk[0]), (13, 5, pnk[0]),
    ]
    for x, y, c in top_outline:
        put(img, x, y, c)

    # Overlapping inner crown leaves on the top plane (y=2..6)
    # Top-back leaf crescent (lit top-left)
    for x, c in [(5, pnk[4]), (6, pnk[4]), (7, pnk[3]), (9, pnk[3]), (10, pnk[2])]:
        put(img, x, 2, c)
    # Curved dark crease & pale scalloped rim of inner crown folds
    crown_details = [
        # Upper-left inner overlapping leaf + pale scalloped edge
        (3, 4, pnk[3]), (4, 3, pnk[4]), (5, 3, pnk[4]), (6, 3, pnk[4]), (7, 3, pnk[3]),
        (4, 4, pnk[4]), (5, 4, pnk[3]), (6, 4, pnk[2]), (7, 4, pnk[1]),
        # Upper-right overlapping crown leaf tucked over left leaf
        (8, 3, pnk[3]), (9, 3, pnk[3]), (10, 3, pnk[2]), (11, 3, pnk[2]),
        (8, 4, pnk[4]), (9, 4, pnk[3]), (10, 4, pnk[2]), (11, 4, pnk[1]), (12, 4, pnk[1]),
        # Tight center bud swirl at y=5..6 before the broad front leaf overlaps it
        (3, 5, pnk[3]), (4, 5, pnk[2]), (5, 5, pnk[1]), (6, 5, pnk[4]), (7, 5, pnk[4]),
        (8, 5, pnk[3]), (9, 5, pnk[2]), (10, 5, pnk[1]), (11, 5, pnk[2]), (12, 5, pnk[1]),
        # Shadow pocket directly behind the broad front leaf's scalloped top edge
        (4, 6, rft[1]), (5, 6, pnk[0]), (6, 6, rft[1]), (7, 6, pnk[0]),
        (8, 6, pnk[0]), (9, 6, rft[1]), (10, 6, pnk[0]), (11, 6, rft[1]),
    ]
    for x, y, c in crown_details:
        put(img, x, y, c)

    # Side crease shadows separating the broad front leaf (x=4..11, y=7..14) from the outer side leaves
    for y in range(7, 13):
        put(img, 3, y, pnk[0] if y >= 9 else rft[1])
        put(img, 12, y, pnk[0])

    # Broad front leaf (x=4..11, y=7..14) with a prominent scalloped top edge at y=6..7!
    # Scallop wave crest highlights along top margin of the broad front leaf:
    scallop_rim = [
        (4, 7, pnk[4]), (5, 7, pnk[4]),
        (6, 6, pnk[4]), (7, 7, pnk[4]),
        (8, 7, pnk[4]), (9, 6, pnk[3]),
        (10, 7, pnk[3]), (11, 7, pnk[2]),
    ]
    for x, y, c in scallop_rim:
        put(img, x, y, c)

    # Shading volume across the broad front leaf (lit upper-left, rich plum lower-right)
    for y in range(8, 14):
        for x in range(4, 12):
            if y == 8:
                col = pnk[3] if x <= 7 else pnk[2]
            elif y in (9, 10):
                col = pnk[2] if x <= 7 else (pnk[2] if x == 8 else pnk[1])
            elif y in (11, 12):
                col = pnk[2] if x <= 5 else (pnk[1] if x <= 9 else rft[1])
            else:
                col = pnk[0]
            put(img, x, y, col)

    # Bottom outline of the broad front leaf sitting tight on the ground
    hline(img, 4, 11, 14, pnk[0])
    put(img, 3, 13, pnk[0])
    put(img, 12, 13, pnk[0])

    # ONE pale forked vein across the broad front leaf:
    # Thick pale midrib rising from base center (x=7..8, y=13) up to y=10, then forking cleanly into two branches
    vein_pixels = [
        # Base stem of vein
        (7, 13, pnk[4]), (8, 13, pnk[3]),
        (7, 12, pnk[5]), (8, 12, pnk[4]),
        (7, 11, pnk[5]),
        (7, 10, pnk[5]),
        # Fork junction at (7, 10) splitting left-up and right-up across the broad front leaf
        (6, 9, pnk[5]), (5, 8, pnk[4]),
        (8, 10, pnk[4]), (9, 9, pnk[4]), (10, 8, pnk[3]),
    ]
    for x, y, c in vein_pixels:
        put(img, x, y, c)

    return img


def make_potting_sieve():
    """
    fa-garden-potting-sieve: 32x32 px
    A broad circular soil sieve rests tilted on a low brick, exposing coarse square iron mesh
    inside a deep ochre wooden rim with a dark front clasp.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ylw = RAMP["yellow"]     # deep ochre wood tones ["#4a3020","#7a5420","#aa8024","#d4ac38","#ecd060","#f8eca0"]
    flw = RAMP["floorwood"]  # warm deep ochre-brown ["#3c1e24","#5c3020","#804818","#a4662c","#c48a48","#dcb070"]
    brk = RAMP["brick"]      # ["#2e1830","#4a2236","#6b2c2b","#893437","#a8503e","#c47452","#dc9c74"]
    stl = RAMP["steel"]      # ["#1c1c2c","#30303f","#484a58","#646874","#848a92","#a8aeb0","#cdd2d0"]
    sol = RAMP["soil"]       # ["#2a1a24","#44282a","#604034","#7e5c44","#9c7a5a","#b89a78"]
    ink = RAMP["ink"]        # ["#1a1226","#2b203f","#3d2f52"]

    # 1. Ground contact shadow under tilted sieve & supporting back-left/upper-left brick
    # Wait: if the sieve rests tilted on a low brick so that it exposes the coarse square iron mesh AND has a dark front clasp:
    # Let's place the low red-terracotta brick propping up the back-left / upper-right or right/left edge so BOTH the brick
    # AND the full circular mesh + front rim with dark front clasp are unmistakably visible!
    # Specifically: propping up the upper-left / back-left rim (x=2..12, y=3..11) OR propping up the right-back/right-side
    # OR propping up the front-left?
    # Let's think: in 3/4 top-down view, if the brick sits under the back-left or back-top edge (say x=3..14, y=2..9, sticking out
    # clearly to the upper-left from under the raised wooden rim!), then tilting the back up onto the brick tips the circular
    # sieve FORWARD toward the viewer, opening up a huge, broad view of the coarse square iron mesh while the lower-right front
    # edge rests directly on the ground with the deep ochre wooden front wall and dark front clasp right in front!
    # Even better: what if the low brick sticks out prominently under the upper-left / left-back rim (x=2..11, y=4..12) OR
    # under the lower-right / upper-right? Let's check visibility:
    # If a low brick sits at the upper-left (x=2..12, y=2..10), part of it is occluded by the sieve's back rim.
    # What if the brick props up the LEFT side of the sieve (x=1..10, y=13..23), tilting the sieve rightward toward bottom-right,
    # OR props up the TOP-RIGHT / BACK-RIGHT (x=19..30, y=3..12) sticking half-way out, OR props up the FRONT-LEFT (x=2..12, y=20..28)?
    # Wait: if the brick props up the UPPER-RIGHT / BACK (x=18..30, y=3..11) or UPPER-LEFT (x=2..13, y=2..10):
    # At upper-left (x=1..12, y=2..11), the brick's entire top face, left front face, and corner stick out past the circular rim!
    # Even clearer: what if the sieve is centered slightly right-down (cx=17, cy=16) and rests tilted on a low brick at the
    # upper-left (x=1..12, y=4..14) OR at the bottom-left (x=2..12, y=21..29)?
    # Wait: if the brick is under the BOTTOM-LEFT or BACK? In real gardening, you prop one side of a soil sieve on a brick.
    # If the brick is at the BACK-LEFT (x=2..12, y=3..12), tilting the back-left UP makes the sieve slope down toward bottom-right,
    # which tilts the mesh TOWARD the 3/4 camera! AND because x=1..8, y=3..12 is outside the circular rim (centered at cx=17, cy=17),
    # 70% of the brick (its 3/4 top plane + left & front vertical brick faces) is completely unobstructed and instantly readable as a brick!
    # Let's double check: at cx=17, cy=17, rx=13, ry=10:
    # At y=9, circle x spans ~6..28. If brick spans x=1..12, y=3..11:
    # Brick top plane: x=2..11, y=3..6 (completely above/left of sieve rim!).
    # Brick front face: x=2..11, y=7..10 (x=2..6 is completely left of the sieve, and the sieve's raised upper-left wooden rim rests right on top of x=6..11, y=6..8!).
    # Wait — if the sieve rests ON TOP of the brick at x=6..11, then the brick is *underneath* the sieve rim! If the brick's top face is at y=3..6 and the sieve is on top of it, the sieve rim at x=6..11 would have to be at y=2..5, covering the brick's top!
    # Aha! Think physically in 3/4 view (y increases downward = closer to viewer / lower to ground):
    # An object UNDERNEATH the raised edge of the sieve has a LARGER y (lower on screen) than the raised rim resting on it!
    # Let's verify that!
    # Ground plane at the back is at y=10.
    # Brick sits on the ground at x=2..13:
    # - Brick bottom touches ground at y=14 (left front) to y=11 (back).
    # - Brick front face is y=10..13.
    # - Brick top face is y=7..9!
    # Now the sieve's raised left/back-left rim rests ON the brick's top face at (x=7..12, y=7..8)!
    # Because the sieve extends to the RIGHT (cx=17.5, right edge x=30, resting on the ground at y=28),
    # at x=2..7 (to the left of the sieve rim!), the brick protrudes out from *under* the raised left side of the sieve:
    # you see the brick's flat top plane (x=2..8, y=7..9), the brick's front face (x=2..9, y=10..13), AND the sieve's left rim
    # clearly sitting right on top of the brick at x=6..11, y=7..9, with a dark cast shadow from the sieve onto the brick top!
    # Let's check that geometry! That's 100% physically accurate in 3/4 perspective AND super clear!

    # Let's trace every coordinate carefully so both the brick and the 32x32 sieve fill most of the canvas cleanly:
    # Canvas: 32x32.
    # Soft contact shadow on ground + loose sifted soil crumbs under the mesh:
    for y in range(13, 31):
        for x in range(1, 31):
            # Shadow under brick (x=2..12, y=13..15)
            if 2 <= x <= 11 and 13 <= y <= 15 and (x + y <= 25):
                put(img, x, y, ink[0])
            # Shadow ellipse under tilted sieve touching ground on right/bottom (centered around x=19, y=23)
            dx = (x - 18.5) / 11.5
            dy = (y - 23.5) / 6.8
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, ink[0])

    # Small heap/scatter of sifted dark soil underneath the tilted mesh (visible on ground & shadow edge)
    soil_crumbs = [
        (11, 27, sol[1]), (12, 28, sol[1]), (14, 29, sol[0]), (24, 29, sol[1]),
        (9, 25, sol[0]), (10, 26, sol[1]), (27, 26, sol[0]),
    ]
    for x, y, c in soil_crumbs:
        put(img, x, y, c)

    # 2. Draw the low brick on the left/upper-left (x=1..12, y=7..15) in 3/4 top-down perspective
    # Angled rectangular clay brick:
    # Top face polygon: (3,7) -> (11,6) -> (13,9) -> (2,10)
    # Front-left vertical face: (2,10) -> (13,9) down by 4 px to (13,13) -> (2,14)
    draw = ImageDraw.Draw(img)
    # Brick top plane
    draw.polygon([(3, 7), (11, 6), (13, 9), (2, 10)], fill=brk[5])
    # Brick front vertical plane
    draw.polygon([(2, 10), (13, 9), (13, 13), (2, 14)], fill=brk[3])

    # Detail & material-outline the brick with brk[0]
    # Top outline
    hline(img, 3, 7, 6, brk[0])
    hline(img, 8, 11, 5, brk[0])
    put(img, 2, 7, brk[0])
    put(img, 1, 8, brk[0])
    put(img, 1, 9, brk[0])
    # Left vertical edge outline
    vline(img, 1, 10, 13, brk[0])
    # Bottom front edge outline
    hline(img, 2, 7, 14, brk[0])
    hline(img, 8, 12, 13, brk[0])
    # Top plane shading & bevel highlight
    hline(img, 3, 7, 7, brk[6])
    hline(img, 8, 11, 6, brk[5])
    put(img, 4, 8, brk[6])
    put(img, 6, 8, brk[4])
    # Front bevel edge between top plane and front face
    hline(img, 2, 7, 10, brk[6])
    hline(img, 8, 12, 9, brk[5])
    # Brick texture pits & shading on front face
    for bx in range(2, 12):
        put(img, bx, 13 if bx < 8 else 12, brk[1])
    put(img, 4, 11, brk[2])
    put(img, 5, 12, brk[4])
    put(img, 8, 11, brk[2])
    put(img, 3, 12, brk[2])

    # Cast shadow from the sieve rim onto the right half of the brick
    for sy in range(6, 13):
        for sx in range(6, 14):
            r, g, b, a = img.getpixel((sx, sy))
            if a == 255:
                if sy <= 9:
                    put(img, sx, sy, brk[2] if sx == 6 else brk[1])
                else:
                    put(img, sx, sy, brk[1] if sx == 6 else brk[0])

    # 3. Broad circular soil sieve tilted down from upper-left (resting on brick) toward lower-right (ground)
    # Tilted ellipse math:
    # Center of top opening: cx = 17.5, cy = 14.5
    # Major/minor axes tilted slightly (+14 degrees clockwise so left side is raised on the brick and right/front rests low!)
    ang = math.radians(14.0)
    cos_a, sin_a = math.cos(ang), math.sin(ang)

    def ellipse_dist(x, y, ecx, ecy, rx, ry):
        dx = x - ecx
        dy = y - ecy
        ux = (dx * cos_a + dy * sin_a) / rx
        uy = (-dx * sin_a + dy * cos_a) / ry
        return math.sqrt(ux * ux + uy * uy)

    # Dimensions of the broad circular sieve:
    # Outer rim top ellipse: ecx=17.5, ecy=14.2, rx=12.8, ry=9.4
    # Inner rim top opening: ecx=17.5, ecy=14.3, rx=10.6, ry=7.6
    # Rim vertical wall height: ~7 pixels deep (so front lower rim reaches y=29, filling 32x32 nicely!)
    ecx, ecy = 17.5, 14.2
    orx, ory = 12.8, 9.4
    irx, iry = 10.5, 7.5
    wall_h = 6.8

    # First, draw the interior of the sieve (visible back inner wooden wall + coarse square iron mesh at the bottom of the rim)
    # Mesh plane sits recessed inside the wooden hoop by ~4.5 px below the top rim!
    mesh_cy = ecy + 4.2

    for y in range(2, 30):
        for x in range(3, 31):
            d_in_top = ellipse_dist(x, y, ecx, ecy, irx, iry)
            if d_in_top <= 1.0:
                # Inside the circular opening of the sieve!
                # Check if we see the recessed mesh or the inner back/side wooden hoop wall above the mesh
                d_mesh = ellipse_dist(x, y, ecx, mesh_cy, irx + 0.3, iry + 0.2)
                if d_mesh <= 1.0 and y >= 8:
                    # Coarse square iron mesh area!
                    # First put subtle dark ground/soil visible through the mesh holes
                    bg = ink[0] if (x + y) % 5 != 0 else sol[0]
                    # tilted square iron wire grid (spacing every 3 pixels, tilted ligeramente with sieve)
                    gx = int(round((x - ecx) * cos_a + (y - mesh_cy) * sin_a)) + 24
                    gy = int(round(-(x - ecx) * sin_a + (y - mesh_cy) * cos_a * 1.25)) + 24
                    on_wire_x = (gx % 3 == 0)
                    on_wire_y = (gy % 3 == 0)

                    # Shadow cast by the upper-left/back inner wooden wall onto the top/left strip of mesh
                    in_rim_shadow = (ellipse_dist(x - 1.2, y - 1.5, ecx, mesh_cy, irx - 0.8, iry - 0.8) > 0.88 and y < 14)

                    if on_wire_x and on_wire_y:
                        # Wire intersection knot (highlight on unshaded mesh)
                        put(img, x, y, stl[2] if in_rim_shadow else stl[5])
                    elif on_wire_x or on_wire_y:
                        if in_rim_shadow:
                            put(img, x, y, stl[1])
                        elif x < 19 and y < 19:
                            put(img, x, y, stl[4] if on_wire_y else stl[3])
                        else:
                            put(img, x, y, stl[3] if on_wire_y else stl[2])
                    else:
                        # Open square hole in the mesh (shows dark ground/sifted soil underneath)
                        put(img, x, y, bg)
                else:
                    # Inner back wooden wall of the deep ochre hoop (above the recessed mesh)
                    # Light comes from top-left, so left inner wall is shaded, right-back inner wall catches diagonal light!
                    if x < 13:
                        put(img, x, y, flw[1])
                    elif x < 18:
                        put(img, x, y, ylw[1])
                    elif x < 24:
                        put(img, x, y, ylw[2] if y % 2 == 0 else flw[3])
                    else:
                        put(img, x, y, ylw[3] if y < 15 else ylw[2])

    # Small clump of dark potting soil + pebble resting on top of the iron mesh (adds unmistakable garden soil-sieve storytelling)
    soil_on_mesh = [
        (15, 16, sol[1]), (16, 16, sol[2]), (17, 16, sol[2]),
        (14, 17, sol[1]), (15, 17, sol[3]), (16, 17, sol[3]), (17, 17, sol[1]),
        (15, 18, sol[0]), (16, 18, sol[1]),
        (20, 18, sol[2]), (21, 18, sol[1]), (20, 19, sol[0]),
    ]
    for x, y, c in soil_on_mesh:
        put(img, x, y, c)

    # Dark inner ring groove where iron mesh meets the inner wooden wall
    for y in range(6, 23):
        for x in range(5, 29):
            d_in_top = ellipse_dist(x, y, ecx, ecy, irx, iry)
            if d_in_top <= 0.98:
                d_mesh = ellipse_dist(x, y, ecx, mesh_cy, irx + 0.2, iry + 0.1)
                if 0.93 <= d_mesh <= 1.04 and y < 16:
                    put(img, x, y, stl[0])

    # Second, draw the outer front vertical wall of the deep ochre wooden rim!
    # Any pixel outside the top outer ellipse (or inside the front lower half) between top rim (ecy) and bottom rim (ecy + wall_h)
    for y in range(6, 31):
        for x in range(3, 32):
            d_top = ellipse_dist(x, y, ecx, ecy, orx, ory)
            # Check vertical column sweep from bottom ellipse up to top ellipse
            # A point (x, y) is on the outer cylinder wall if for some shift s in [0, wall_h], (x, y - s) is inside the outer ellipse,
            # AND (x, y) is NOT inside the top outer ellipse (d_top > 1.0).
            if d_top > 0.97:
                on_wall = False
                min_d = 99.0
                best_s = 0.0
                for step in range(1, int(wall_h * 2) + 1):
                    s = step * 0.5
                    d_s = ellipse_dist(x, y - s, ecx, ecy, orx, ory)
                    if d_s <= 1.0:
                        on_wall = True
                        if d_s < min_d:
                            min_d = d_s
                            best_s = s
                if on_wall:
                    d_bot = ellipse_dist(x, y - wall_h, ecx, ecy, orx, ory)
                    # Determine outline vs shaded deep-ochre bentwood cylinder face
                    # Leftmost and rightmost cylinder boundaries or bottom edge
                    d_left = ellipse_dist(x - 1, y - best_s, ecx, ecy, orx, ory)
                    d_right = ellipse_dist(x + 1, y - best_s, ecx, ecy, orx, ory)
                    d_down = ellipse_dist(x, (y + 1) - wall_h, ecx, ecy, orx, ory)
                    is_bottom_edge = (d_bot <= 1.0 and d_down > 1.0)
                    is_side_edge = (d_left > 1.0 or d_right > 1.0)

                    if is_bottom_edge or is_side_edge:
                        put(img, x, y, flw[0])
                    else:
                        # Cylinder lighting across x (top-left light source):
                        # Left-front (x=5..13) is brightly lit ochre; center-front (x=14..21) is rich mid ochre;
                        # right-front (x=22..30) curves into deep warm shadow.
                        grain = ((y - int(x * 0.2)) % 4 == 0)
                        if x <= 9:
                            col = ylw[3] if not grain else ylw[2]
                        elif x <= 15:
                            col = ylw[4] if (x <= 12 and not grain) else ylw[3]
                        elif x <= 21:
                            col = ylw[2] if not grain else flw[3]
                        elif x <= 26:
                            col = ylw[1] if not grain else flw[1]
                        else:
                            col = flw[1]
                        # Slight vertical darkening near very bottom rim band
                        if best_s > wall_h - 1.2 and col in (ylw[4], ylw[3], ylw[2]):
                            col = ylw[2] if col == ylw[4] else ylw[1]
                        put(img, x, y, col)

    # Third, draw the top flat face of the deep ochre wooden rim (between inner ellipse irx,iry and outer ellipse orx,ory)
    for y in range(2, 26):
        for x in range(3, 32):
            d_out = ellipse_dist(x, y, ecx, ecy, orx, ory)
            d_in = ellipse_dist(x, y, ecx, ecy, irx, iry)
            if d_out <= 1.02 and d_in >= 0.96:
                # Check outer & inner outlines of the wooden rim's top ring
                out_edge = (
                    ellipse_dist(x - 1, y, ecx, ecy, orx, ory) > 1.02
                    or ellipse_dist(x + 1, y, ecx, ecy, orx, ory) > 1.02
                    or ellipse_dist(x, y - 1, ecx, ecy, orx, ory) > 1.02
                    or ellipse_dist(x, y + 1, ecx, ecy, orx, ory) > 1.02
                )
                in_edge = (
                    ellipse_dist(x - 1, y, ecx, ecy, irx, iry) < 0.96
                    or ellipse_dist(x + 1, y, ecx, ecy, irx, iry) < 0.96
                    or ellipse_dist(x, y - 1, ecx, ecy, irx, iry) < 0.96
                    or ellipse_dist(x, y + 1, ecx, ecy, irx, iry) < 0.96
                )
                if out_edge:
                    # Outer edge of top plane: dark outline on back/top/sides, bright ochre bevel on front-left lip!
                    if y > 15 and x < 22:
                        put(img, x, y, ylw[4] if x < 16 else ylw[3])
                    elif y > 17 and x >= 22:
                        put(img, x, y, ylw[2])
                    else:
                        put(img, x, y, flw[0])
                elif in_edge:
                    # Inner edge of top plane: dark outline on top-left overhang, lit highlight on lower-right inner lip
                    if y < 14:
                        put(img, x, y, flw[0])
                    else:
                        put(img, x, y, ylw[4] if x < 20 else ylw[3])
                else:
                    # Flat top wooden hoop surface: brightest on upper-left & left-front, warm ochre on right
                    if x + y < 26:
                        put(img, x, y, ylw[5] if (x + y) % 5 == 0 else ylw[4])
                    elif x < 21:
                        put(img, x, y, ylw[4])
                    else:
                        put(img, x, y, ylw[3])

    # Fourth, draw the DARK FRONT CLASP fastening the overlapped bentwood rim on the front face!
    # Positioned prominently on the front wooden wall around x=15..20, y=22..29 (slightly right-of-center following the tilt)
    # Dark iron strap / clasp plate + rivets + overlapping wood seam line
    # Vertical bentwood overlap seam just behind clasp at x=15
    vline(img, 14, 23, 28, flw[1])

    # Clasp dark iron plate & bracket wrapping from front lip down to bottom edge (x=15..20, y=22..29)
    # Outer dark steel outline: stl[0], dark iron body: stl[1], subtle bevel & rivet glint: stl[2], stl[3]
    rect(img, 15, 23, 20, 28, stl[0])
    rect(img, 16, 24, 19, 27, stl[1])
    # Top hook clip of the clasp gripping over the front rim edge at y=22..23
    hline(img, 16, 19, 22, stl[0])
    hline(img, 16, 18, 23, stl[2])
    # Center latch bar / buckle tongue across the dark clasp
    hline(img, 16, 19, 25, stl[0])
    put(img, 17, 25, stl[3])
    put(img, 18, 25, stl[2])
    # Four corner iron rivets on the clasp/wood strap
    put(img, 16, 24, stl[3])
    put(img, 19, 24, stl[2])
    put(img, 16, 27, stl[2])
    put(img, 19, 27, stl[1])
    # Flanking iron strap tabs extending 1px left and right with rivets into the ochre wood
    for ry in (25, 26):
        put(img, 14, ry, stl[0])
        put(img, 21, ry, stl[0])
    put(img, 14, 25, stl[2])
    put(img, 21, 25, stl[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-garden-rolled-turf": (make_rolled_turf(), (32, 16)),
        "fa-garden-layered-cabbage": (make_layered_cabbage(), (16, 16)),
        "fa-garden-potting-sieve": (make_potting_sieve(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()