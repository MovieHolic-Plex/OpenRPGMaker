import sys
import os
import math
import random
from pathlib import Path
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


def hline(img, x0, x1, y, c):
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vline(img, x, y0, y1, c):
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: non-palette RGB {(r, g, b)} at ({x},{y})")


def draw_dwarven_gong():
    """
    32x32 px: Broad octagonal bronze shift gong filling a low freestanding iron yoke,
    with two stout suspension loops above and a raised copper boss centered on its face.
    Strict 3/4 top-down perspective: top header/rim planes clearly visible above front depth.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    iron = PAL["kuro"]       # dark iron frame/yoke (0..7)
    bronze = PAL["yellow"]   # warm bronze gong (0..5)
    cha = PAL["cha"]         # bronze rim depth & dark shadow accents
    copper = PAL["orange"]   # copper boss & warm suspension accents (0..5)
    shadow = PAL["ink"][0]   # opaque contact shadow

    # 1. Contact shadow under yoke feet and low base stretcher (y=28..30)
    hline(img, 3, 28, 30, shadow)
    hline(img, 2, 29, 29, shadow)
    hline(img, 2, 8, 28, shadow)
    hline(img, 23, 29, 28, shadow)

    # 2. Freestanding iron yoke - top overhead crossbeam (3/4 top plane y=2..4, front y=5..6)
    # Top plane of crossbeam
    rect(img, 3, 2, 28, 2, iron[0])
    rect(img, 3, 3, 28, 3, iron[5])
    px(img, 3, 3, iron[0])
    px(img, 28, 3, iron[0])
    rect(img, 4, 3, 18, 3, iron[6])  # top-left bright catchlight
    rect(img, 3, 4, 28, 4, iron[4])
    px(img, 3, 4, iron[0])
    px(img, 28, 4, iron[0])
    # Front face of crossbeam
    rect(img, 3, 5, 28, 5, iron[2])
    px(img, 3, 5, iron[0])
    px(img, 28, 5, iron[0])
    hline(img, 4, 15, 5, iron[3])
    hline(img, 3, 28, 6, iron[0])

    # Top corner brackets / rivets on crossbeam
    for bx in (5, 26):
        px(img, bx, 3, iron[7])
        px(img, bx, 5, iron[1])

    # 3. Side pillars & low freestanding feet of the iron yoke
    # Left pillar (x=2..5, y=4..29) - top-left lit
    rect(img, 2, 5, 5, 27, iron[0])
    vline(img, 3, 5, 26, iron[4])
    vline(img, 3, 5, 16, iron[5])
    vline(img, 4, 5, 26, iron[2])
    # Left stepped iron foot (3/4 top plane at y=24..26, front face y=27..29)
    rect(img, 1, 24, 6, 29, iron[0])
    hline(img, 2, 5, 25, iron[5])
    hline(img, 2, 5, 26, iron[4])
    hline(img, 2, 5, 27, iron[2])
    hline(img, 2, 5, 28, iron[1])

    # Right pillar (x=26..29, y=4..29) - shaded side
    rect(img, 26, 5, 29, 27, iron[0])
    vline(img, 27, 5, 26, iron[3])
    vline(img, 28, 5, 26, iron[1])
    # Right stepped iron foot
    rect(img, 25, 24, 30, 29, iron[0])
    hline(img, 26, 29, 25, iron[4])
    hline(img, 26, 29, 26, iron[3])
    hline(img, 26, 29, 27, iron[2])
    hline(img, 26, 29, 28, iron[1])

    # Low bottom iron cradle bar / stretcher connecting feet (3/4 top plane y=26..27, front y=28..29)
    rect(img, 6, 26, 25, 29, iron[0])
    hline(img, 6, 25, 27, iron[3])
    hline(img, 7, 17, 27, iron[4])
    hline(img, 6, 25, 28, iron[1])

    # 4. Two stout suspension loops/shackles at x=10..12 and x=19..21 (y=5..10)
    for lx in (10, 19):
        rect(img, lx, 5, lx + 2, 10, iron[0])
        px(img, lx + 1, 5, iron[5])
        px(img, lx + 1, 6, iron[6])
        px(img, lx + 1, 7, iron[3])
        px(img, lx + 1, 8, copper[3])  # bronze/copper grommet link
        px(img, lx + 1, 9, copper[4])

    # 5. Broad octagonal bronze shift gong (x=6..25, y=8..27 -> 20x20 bounds)
    # 3/4 top-down thickness: visible top octagonal bevel/rim thickness at y=8..10,
    # front octagonal face y=10..27.
    def oct_span(y, y_top, y_bot):
        # Returns (x_left, x_right) for an octagon of width 20 (x=6..25)
        dy_top = y - y_top
        dy_bot = y_bot - y
        cut = 0
        if dy_top < 5:
            cut = 5 - dy_top
        elif dy_bot < 5:
            cut = 5 - dy_bot
        return 6 + cut, 25 - cut

    # Back/top thickness rim of the gong (3/4 top plane at y=8..10)
    for y in range(8, 26):
        xl, xr = oct_span(y, 8, 25)
        for x in range(xl, xr + 1):
            px(img, x, y, bronze[0])

    # Fill top thickness bevel (y=9..10) showing thick cast bronze top edge
    for y in (9, 10):
        xl, xr = oct_span(y, 8, 25)
        for x in range(xl + 1, xr):
            px(img, x, y, bronze[5] if x < 18 else bronze[4])

    # Re-stamp suspension loop front pins overlapping top of gong (y=9..11)
    for lx in (10, 19):
        px(img, lx, 9, iron[0])
        px(img, lx + 2, 9, iron[0])
        px(img, lx + 1, 9, iron[5])
        px(img, lx + 1, 10, iron[3])
        px(img, lx + 1, 11, bronze[0])

    # Front octagonal face of gong (y=10..27)
    for y in range(10, 28):
        xl, xr = oct_span(y, 10, 27)
        for x in range(xl, xr + 1):
            is_border = (
                y == 10
                or y == 27
                or x == xl
                or x == xr
            )
            if is_border:
                # Dark bronze outline (bronze[0])
                if y == 10 and xl < x < xr:
                    # Ridge separating top plane from front face
                    px(img, x, y, bronze[4] if x < 19 else bronze[3])
                else:
                    px(img, x, y, bronze[0])
            else:
                # Directional top-left lighting across octagonal bronze plate
                diag = (x - 6) + (y - 10)
                if diag < 11:
                    col = bronze[4]
                elif diag < 20:
                    col = bronze[3]
                elif diag < 27:
                    col = bronze[2]
                else:
                    col = bronze[1]
                px(img, x, y, col)

    # Inner octagonal hammered rim groove on gong face for unmistakable dwarven craft
    for y in range(12, 26):
        xl, xr = oct_span(y, 10, 27)
        ixl, ixr = xl + 2, xr - 2
        if y == 12:
            hline(img, ixl, ixr, y, bronze[1])
        elif y == 13:
            hline(img, ixl, ixr, y, bronze[5])
        elif y == 25:
            hline(img, ixl, ixr, y, bronze[4] if y < 25 else bronze[1])
            hline(img, ixl + 1, ixr - 1, y, bronze[2])
        else:
            px(img, ixl, y, bronze[1])
            px(img, ixl + 1, y, bronze[5] if y < 20 else bronze[4])
            px(img, ixr, y, bronze[1])

    # Subtle specular diagonal gleam on upper-left bronze face
    px(img, 11, 14, bronze[5])
    px(img, 12, 14, bronze[5])
    px(img, 10, 15, bronze[5])
    px(img, 11, 15, bronze[5])

    # 6. Raised copper boss centered on face (center ~(15.5, 18.5), diameter 8px: x=12..19, y=15..22)
    # Drawn with 3/4 top-down relief: visible top dome curve lit from top-left, deeper bottom shadow
    boss_shadow_pts = [
        (13, 23), (14, 23), (15, 23), (16, 23), (17, 23), (18, 23),
        (19, 22), (20, 20), (20, 19), (20, 18)
    ]
    for sx, sy in boss_shadow_pts:
        px(img, sx, sy, cha[2])

    for y in range(15, 23):
        for x in range(12, 20):
            dx = x - 15.5
            dy = y - 18.5
            dist2 = dx * dx + dy * dy
            if dist2 <= 16.5:
                if dist2 >= 10.5:
                    px(img, x, y, copper[0])
                else:
                    # 3/4 dome shading shifted slightly upward for top plane visibility
                    ldx = x - 14.3
                    ldy = y - 16.8
                    ld2 = ldx * ldx + ldy * ldy
                    if ld2 < 2.2:
                        px(img, x, y, copper[5])
                    elif ld2 < 5.5:
                        px(img, x, y, copper[4])
                    elif ld2 < 10.5:
                        px(img, x, y, copper[3])
                    elif ld2 < 16.0:
                        px(img, x, y, copper[2])
                    else:
                        px(img, x, y, copper[1])

    return img


def draw_dwarven_drill_chuck():
    """
    16x32 px: Detached iron boring head standing on its square heel,
    with a blunt conical tip above two broad silver cutting flights winding down the black front.
    Strict 3/4 top-down view: blunt tip plateau and helical top ledges + square heel top plane visible.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    black_iron = PAL["kuro"]   # dark black-iron body (0..7)
    silver = PAL["steel"]      # bright silver cutting flights (0..6)
    cool = PAL["coolwhite"]    # extra bright specular edge on silver flights
    shadow = PAL["ink"][0]     # contact shadow

    # 1. Ground contact shadow beneath square heel (y=29..30)
    hline(img, 2, 13, 30, shadow)
    hline(img, 1, 14, 29, shadow)

    # 2. Square drive heel at base (x=2..13, y=22..29)
    # 3/4 top plane of square heel shoulder (y=22..24) + front/side block face (y=25..29)
    rect(img, 2, 22, 13, 29, black_iron[0])
    # Top shoulder bevel of square heel (visible 3/4 top surface around cylindrical shank)
    hline(img, 3, 12, 23, black_iron[4])
    hline(img, 3, 8, 23, black_iron[5])
    hline(img, 3, 12, 24, black_iron[3])
    hline(img, 4, 9, 24, black_iron[4])
    # Ridge line at front edge of square heel top plane
    hline(img, 3, 9, 25, black_iron[5])
    hline(img, 10, 12, 25, black_iron[3])
    # Front face of square heel (y=26..28) with subtle recessed drive pin/slot
    for y in range(26, 29):
        for x in range(3, 13):
            if x < 6:
                c = black_iron[3]
            elif x < 10:
                c = black_iron[2]
            else:
                c = black_iron[1]
            px(img, x, y, c)
    # Recessed locking pin hole on square heel front
    px(img, 7, 27, black_iron[0])
    px(img, 8, 27, black_iron[0])
    px(img, 8, 28, black_iron[4])

    # Cylindrical collar transition above square heel (x=4..11, y=20..23)
    rect(img, 4, 20, 11, 23, black_iron[0])
    for y in range(21, 23):
        px(img, 5, y, black_iron[4])
        px(img, 6, y, black_iron[3])
        px(img, 7, y, black_iron[2])
        px(img, 8, y, black_iron[2])
        px(img, 9, y, black_iron[1])
        px(img, 10, y, black_iron[1])
    # Elliptical bottom seam of collar sitting on square heel top plane
    hline(img, 5, 10, 23, black_iron[1])

    # 3. Boring head core & blunt conical tip (y=2..21)
    # Conical taper from blunt top plateau (y=2..4, x=6..9) widening to x=3..12 at y=9..20
    cone_bounds = {
        2: (6, 9),
        3: (5, 10),
        4: (5, 10),
        5: (4, 11),
        6: (4, 11),
        7: (3, 12),
        8: (3, 12),
    }
    for y in range(2, 21):
        xl, xr = cone_bounds.get(y, (3, 12))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 2:
                px(img, x, y, black_iron[0])
            else:
                # Dark black-iron core flutes shaded left-to-right
                frac = (x - xl) / max(1, (xr - xl))
                if frac < 0.32:
                    px(img, x, y, black_iron[3])
                elif frac < 0.62:
                    px(img, x, y, black_iron[2])
                else:
                    px(img, x, y, black_iron[1])

    # Blunt conical tip 3/4 top plateau (oval flat/blunt crown at y=3..4)
    hline(img, 6, 9, 3, silver[5])
    px(img, 6, 3, cool[4])
    px(img, 7, 3, cool[5])
    hline(img, 6, 9, 4, silver[4])
    px(img, 9, 4, silver[3])
    # Conical tip bevel below blunt plateau (y=5..7)
    px(img, 5, 5, silver[4])
    px(img, 6, 5, silver[5])
    px(img, 7, 5, silver[3])
    px(img, 8, 5, black_iron[3])
    px(img, 9, 5, black_iron[2])
    px(img, 10, 5, black_iron[1])

    px(img, 5, 6, silver[3])
    px(img, 6, 6, black_iron[3])
    px(img, 7, 6, black_iron[2])
    px(img, 8, 6, black_iron[2])
    px(img, 9, 6, black_iron[1])

    # 4. Two broad silver cutting flights winding diagonally down the black front
    # Flight 1 (upper broad helical blade): winds from top-left (x=3..6, y=7..9) across front to right (x=10..13, y=12..14)
    # Flight 2 (lower broad helical blade): winds from mid-left (x=2..5, y=13..15) across front to lower-right (x=10..13, y=18..20)
    # Each flight shows a 3/4 top helical ledge (brightest coolwhite/silver) + 3px broad front bevel + dark steel[0] outline.
    def draw_helical_flight(y_start_left):
        # Sweeps across x=2..13
        for x in range(2, 14):
            # Helical curve gently drops as x goes from left to right (3/4 cylinder wrap)
            t = (x - 2) / 11.0
            yc = int(round(y_start_left + 4.8 * t + 0.6 * math.sin(t * math.pi)))
            # Protrudes 1px wider than the black core at the edges (x=2 and x=13)
            if x in (2, 13):
                px(img, x, yc - 1, silver[0])
                px(img, x, yc, silver[5] if x == 2 else silver[3])
                px(img, x, yc + 1, silver[4] if x == 2 else silver[2])
                px(img, x, yc + 2, silver[0])
            else:
                # Top outline / dark flute shadow directly above upper cutting lip
                px(img, x, yc - 2, black_iron[0])
                # 3/4 visible top plane of the helical cutting flight
                if x <= 8:
                    top_col = cool[5] if x in (4, 5, 6) else silver[6]
                elif x <= 10:
                    top_col = silver[5]
                else:
                    top_col = silver[4]
                px(img, x, yc - 1, top_col)

                # Broad silver flight front face (2 pixels tall)
                if x <= 6:
                    mid_col = silver[5]
                    low_col = silver[4]
                elif x <= 9:
                    mid_col = silver[4]
                    low_col = silver[3]
                else:
                    mid_col = silver[3]
                    low_col = silver[2]
                px(img, x, yc, mid_col)
                px(img, x, yc + 1, low_col)

                # Bottom edge outline of silver flight + deep flute undercut shadow on black core
                px(img, x, yc + 2, silver[0])
                if yc + 3 <= 20:
                    px(img, x, yc + 3, black_iron[0])

    draw_helical_flight(8)
    draw_helical_flight(14)

    # Small upper-right rear flight wrap hint near y=7..9 so helix looks 3D cylindrical
    px(img, 11, 7, silver[0])
    px(img, 12, 7, silver[0])
    px(img, 11, 8, silver[4])
    px(img, 12, 8, silver[3])
    px(img, 13, 8, silver[0])
    px(img, 11, 9, silver[2])
    px(img, 12, 9, silver[2])
    px(img, 13, 9, silver[0])

    return img


def draw_dwarven_pig_mold():
    """
    32x16 px: Low charcoal-gray casting mold with three deep loaf-shaped hollows
    across its upper face and a copper spill hardened over the notched front lip.
    Strict 3/4 top-down perspective: broad upper deck (y=2..8, ~45% height) above battered front wall (y=9..14).
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    charcoal = PAL["ibushi"]  # charcoal-gray cast iron/stone mold (0..7)
    dark_k = PAL["kuro"]      # deep interior cavity shadows
    copper = PAL["orange"]    # hardened copper spill (0..5)
    aka = PAL["aka"]          # oxidized copper crust accents
    shadow = PAL["ink"][0]    # contact shadow

    # 1. Contact shadow beneath low heavy mold (y=13..15)
    hline(img, 3, 29, 15, shadow)
    hline(img, 2, 30, 14, shadow)
    px(img, 30, 13, shadow)
    px(img, 30, 12, shadow)

    # 2. Mold body silhouette in strict 3/4 top-down view
    # Top face tapers slightly inward toward back (trapezoid in 3/4 view, NOT isometric):
    # y=2..8 is the broad upper deck; y=9..13 is the thick sloped front wall with end lugs.
    top_spans = {
        2: (4, 27),
        3: (3, 28),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
    }
    # Draw upper face & outline
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            if y == 2 or x == xl or x == xr:
                px(img, x, y, charcoal[0])
            else:
                # Top deck lit from top-left
                if y == 3:
                    c = charcoal[5] if x < 22 else charcoal[4]
                elif y <= 6:
                    c = charcoal[4] if x < 20 else charcoal[3]
                else:
                    c = charcoal[4] if x < 16 else charcoal[3]
                px(img, x, y, c)

    # Heavy lifting lugs / ears protruding on left (x=1..2) and right (x=29..30) at y=5..11
    # Left lug
    rect(img, 1, 6, 2, 11, charcoal[0])
    px(img, 2, 6, charcoal[5])
    px(img, 1, 7, charcoal[0])
    px(img, 2, 7, charcoal[4])
    px(img, 2, 8, charcoal[3])
    px(img, 2, 9, charcoal[2])
    px(img, 2, 10, charcoal[1])
    # Right lug
    rect(img, 29, 6, 30, 11, charcoal[0])
    px(img, 29, 6, charcoal[3])
    px(img, 29, 7, charcoal[3])
    px(img, 29, 8, charcoal[2])
    px(img, 29, 9, charcoal[1])
    px(img, 29, 10, charcoal[1])

    # Front lip ridge at y=8 (bright top-front bevel separating upper plane from front wall)
    for x in range(3, 29):
        px(img, x, 8, charcoal[5] if x < 18 else charcoal[4])

    # 3. Front face of the low casting mold (y=9..13, x=2..29)
    for y in range(9, 14):
        xl, xr = (3, 28) if y == 13 else (2, 29)
        for x in range(xl, xr + 1):
            if y == 13 or x == xl or x == xr:
                px(img, x, y, charcoal[0])
            else:
                # Top-left lit charcoal front face with subtle foundry pitting texture
                if y == 9:
                    c = charcoal[3] if x < 16 else charcoal[2]
                elif y <= 11:
                    c = charcoal[2] if x < 18 else charcoal[1]
                else:
                    c = charcoal[1]
                px(img, x, y, c)

    # Subtle foundry rib / texture marks on charcoal front wall
    for rx in (6, 11, 21, 25):
        px(img, rx, 10, charcoal[3] if rx < 16 else charcoal[2])
        px(img, rx, 11, charcoal[1])

    # 4. Three deep loaf-shaped ingot hollows across the upper face
    # Positioned side-by-side across top deck:
    # Hollow 1: x=5..10, y=4..7
    # Hollow 2 (center, feeding the notched front lip): x=13..18, y=4..7
    # Hollow 3: x=21..26, y=4..7
    # In 3/4 top-down view, we see the dark overhang of the back/left inner walls (top-left light blocked)
    # and slightly lit right/bottom inner walls + deep dark floor!
    hollows = [(5, 10), (13, 18), (21, 26)]
    for (hx0, hx1) in hollows:
        # Rounded loaf corners: y=4 and y=7 inset by 1px at corners for loaf shape
        for y in range(4, 8):
            for x in range(hx0, hx1 + 1):
                # Corner rounding of loaf hollow
                if (y == 4 or y == 7) and (x == hx0 or x == hx1):
                    px(img, x, y, charcoal[3])
                    continue
                if y == 4:
                    # Back inner wall in deep cast shadow
                    px(img, x, y, dark_k[0])
                elif y == 5:
                    if x == hx0:
                        px(img, x, y, dark_k[0])  # shaded left inner wall
                    elif x == hx1:
                        px(img, x, y, charcoal[2])  # top-left light hitting right inner sloped wall
                    else:
                        px(img, x, y, dark_k[1])  # deep hollow bottom
                elif y == 6:
                    if x == hx0:
                        px(img, x, y, dark_k[1])
                    elif x == hx1:
                        px(img, x, y, charcoal[3])  # lit right inner slope
                    else:
                        px(img, x, y, dark_k[1] if x < (hx0 + hx1) // 2 else dark_k[2])
                elif y == 7:
                    # Inner front bevel catching a sliver of top-left light
                    px(img, x, y, charcoal[2] if x > hx0 + 1 else dark_k[2])

        # Bright crisp rim highlight along bottom/right lip of each hollow
        hline(img, hx0 + 1, hx1 - 1, 8, charcoal[6] if hx0 < 20 else charcoal[5])

    # Residual cooled copper pool / slag glint in bottom of center hollow (x=14..17, y=6..7)
    px(img, 14, 6, copper[1])
    px(img, 15, 6, copper[3])
    px(img, 16, 6, copper[2])
    px(img, 17, 6, copper[1])
    px(img, 15, 7, copper[4])
    px(img, 16, 7, copper[3])

    # 5. Notched front pouring lip at center (x=14..17, y=7..9) & hardened copper spill (y=7..14)
    # Dark notch cut into the charcoal front lip flanking the spill
    px(img, 13, 8, charcoal[1])
    px(img, 13, 9, charcoal[0])
    px(img, 18, 8, charcoal[1])
    px(img, 18, 9, charcoal[0])

    # Hardened copper spill flowing out of the center hollow over the notched front lip
    # and pooling into a thick droplet lobe down the front wall onto the ground lip (y=7..14)
    # Outline of hardened copper spill (copper[0])
    spill_pixels = {
        7: [(14, copper[0]), (15, copper[4]), (16, copper[3]), (17, copper[0])],
        8: [(14, copper[3]), (15, copper[5]), (16, copper[4]), (17, copper[2])],
        9: [(13, copper[0]), (14, copper[4]), (15, copper[5]), (16, copper[3]), (17, copper[2]), (18, copper[0])],
        10: [(13, copper[0]), (14, copper[3]), (15, copper[4]), (16, copper[3]), (17, copper[1]), (18, copper[0])],
        11: [(12, copper[0]), (13, copper[3]), (14, copper[4]), (15, copper[3]), (16, copper[2]), (17, copper[1]), (18, copper[0])],
        12: [(12, copper[0]), (13, copper[4]), (14, copper[5]), (15, copper[3]), (16, copper[2]), (17, aka[3]), (18, copper[0])],
        13: [(12, copper[0]), (13, copper[2]), (14, copper[3]), (15, copper[2]), (16, copper[1]), (17, copper[0])],
        14: [(13, copper[0]), (14, copper[0]), (15, copper[0]), (16, copper[0])],
    }
    for sy, row in spill_pixels.items():
        for sx, scol in row:
            px(img, sx, sy, scol)

    # Extra small secondary frozen drip beside main spill (x=18..19, y=10..12) for organic molten read
    px(img, 19, 10, copper[0])
    px(img, 18, 11, copper[3])
    px(img, 19, 11, copper[0])
    px(img, 18, 12, copper[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-gong": (draw_dwarven_gong(), (32, 32)),
        "fa-dwarven-drill-chuck": (draw_dwarven_drill_chuck(), (16, 32)),
        "fa-dwarven-pig-mold": (draw_dwarven_pig_mold(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()