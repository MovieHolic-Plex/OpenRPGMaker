import sys
import os
import math
import random
import pathlib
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}

def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)

def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)

def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)

def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)

def validate_sprite(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_bards_tip_hat():
    """
    fa-bards-tip-hat: 32x16 px.
    Upturned wine-red felt hat resting on its creased crown,
    broad feather jutting past the brim, three bright coins visible inside.
    Strict 3/4 top-down: wide upturned brim opening on top (~40% height),
    front face showing folded brim curl, ribbon band, and creased crown base.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    m = PAL["maple"]      # wine-red felt: 0..5
    ink = PAL["ink"]      # contact shadow
    yel = PAL["yellow"]   # gold coins & band buckle
    crm = PAL["cream"]    # feather / lining accent
    tl = PAL["teal"]      # plume accent

    # 1. Soft opaque contact shadow under resting creased crown (x=5..24, y=13..15)
    hline(img, 7, 23, 15, ink[0])
    hline(img, 5, 24, 14, ink[1])
    hline(img, 6, 22, 13, ink[1])
    # Slight shadow under jutting feather tip on right
    hline(img, 25, 28, 12, ink[0])

    # 2. Resting creased crown (front/bottom body below upturned brim: y=9..14, x=6..23)
    # Outline in maple[0]
    for y in range(9, 14):
        x_left = 6 + (1 if y >= 13 else 0)
        x_right = 23 - (1 if y >= 13 else 0)
        hline(img, x_left, x_right, y, m[0])
    hline(img, 8, 21, 14, m[0])
    # Dip in the bottom center for the creased crown resting on floor
    put(img, 14, 14, ink[0])
    put(img, 15, 14, ink[0])

    # Fill front face of upturned crown (top-left lit, right/bottom shaded, center crease)
    for y in range(9, 14):
        xl = 7 + (1 if y >= 13 else 0)
        xr = 22 - (1 if y >= 13 else 0)
        for x in range(xl, xr + 1):
            if y == 13:
                col = m[1]
            elif x < 12:
                col = m[3] if y < 11 else m[2]
            elif x in (14, 15):
                # Central vertical crease indentation
                col = m[1] if y >= 11 else m[2]
            elif x == 13:
                col = m[4] if y == 10 else m[3]
            elif x < 19:
                col = m[2] if y < 12 else m[1]
            else:
                col = m[1]
            put(img, x, y, col)

    # Dark hatband / ribbon visible around crown just under the brim (y=9..10)
    hline(img, 6, 22, 9, PAL["darkwood"][0])
    hline(img, 7, 13, 9, PAL["darkwood"][2])
    hline(img, 14, 21, 9, PAL["darkwood"][1])
    # Small gold buckle on left-front of hatband
    put(img, 9, 9, yel[4])
    put(img, 10, 9, yel[3])
    put(img, 9, 10, yel[2])
    put(img, 10, 10, yel[1])

    # 3. Broad upturned brim (3/4 top-down oval opening: x=2..26, y=2..9)
    # Back brim arc (y=2..5)
    hline(img, 8, 20, 1, m[0])
    hline(img, 5, 23, 2, m[0])
    hline(img, 3, 25, 3, m[0])
    hline(img, 2, 26, 4, m[0])
    hline(img, 2, 26, 5, m[0])
    hline(img, 2, 26, 6, m[0])
    hline(img, 3, 25, 7, m[0])
    hline(img, 5, 23, 8, m[0])

    # Brim top ring thickness & shading (sweeping curved cavalier brim)
    hline(img, 8, 16, 2, m[4])
    hline(img, 17, 20, 2, m[3])
    hline(img, 5, 9, 3, m[5])   # Top-left bright felt rim highlight
    hline(img, 10, 19, 3, m[3])
    hline(img, 20, 23, 3, m[2])
    # Left & right brim wings
    for y in (4, 5, 6):
        put(img, 3, y, m[4] if y < 6 else m[3])
        put(img, 4, y, m[3])
        put(img, 24, y, m[2])
        put(img, 25, y, m[1])

    # 4. Deep interior bowl of upturned hat (x=5..23, y=3..7)
    for y in range(3, 8):
        xl = 6 if y in (3, 7) else 5
        xr = 22 if y in (3, 7) else 23
        for x in range(xl, xr + 1):
            # Interior shaded inversely: top-left inner wall is in shadow, bottom-right inner wall catches top-left light
            if y == 3:
                col = m[0] if x < 14 else m[1]
            elif y == 4:
                col = m[1] if x < 13 else m[2]
            elif y in (5, 6):
                if x < 10:
                    col = m[1]
                elif x in (14, 15):
                    # Inner crown crease ridge pushing up slightly inside bowl
                    col = m[3]
                else:
                    col = m[2]
            else:
                col = m[2]
            put(img, x, y, col)

    # 5. Front brim lip / curled roll in front of interior opening (y=7..8)
    hline(img, 6, 15, 7, m[4])
    hline(img, 16, 22, 7, m[3])
    hline(img, 4, 7, 7, m[5])   # Rolled left brim highlight
    hline(img, 6, 14, 8, m[3])
    hline(img, 15, 22, 8, m[2])
    hline(img, 8, 20, 8, m[0])  # Crisp separation above ribbon band at y=9 -> wait keep lip thick:
    hline(img, 7, 14, 8, m[3])
    hline(img, 15, 21, 8, m[2])

    # 6. Broad feather tucked into band/brim and jutting past the right brim (x=18..30, y=1..7)
    # Quill shaft starting inside/band area (x=17,y=7) sweeping out to (x=30,y=3)
    # Feather outline in cream[0] / teal[0]
    feather_pixels = [
        # (x, y, color)
        # Quill base tucked at right band/brim
        (18, 7, crm[1]), (19, 7, crm[3]), (20, 6, crm[4]),
        # Broad plume body jutting out past x=26 up to x=30
        (21, 3, crm[0]), (22, 2, crm[0]), (23, 2, crm[0]), (24, 1, crm[0]), (25, 1, crm[0]),
        (26, 1, crm[0]), (27, 1, crm[0]), (28, 1, crm[0]), (29, 2, crm[0]), (30, 2, crm[0]),
        (30, 3, crm[0]), (30, 4, crm[0]), (29, 5, crm[0]), (28, 6, crm[0]), (27, 6, crm[0]),
        (26, 7, crm[0]), (25, 7, crm[0]), (24, 7, crm[0]), (23, 7, crm[0]), (22, 7, crm[0]),
        (20, 5, crm[0]), (21, 4, crm[0]),
        # Upper bright vane of feather (cream + white highlight)
        (22, 3, crm[5]), (23, 3, crm[6]), (24, 2, crm[6]), (25, 2, crm[6]), (26, 2, crm[6]),
        (27, 2, crm[5]), (28, 2, crm[5]), (29, 3, crm[4]),
        # Central bright rachis / spine
        (21, 5, crm[5]), (22, 5, crm[6]), (23, 4, crm[6]), (24, 4, crm[6]), (25, 3, crm[6]),
        (26, 3, crm[6]), (27, 3, crm[6]), (28, 3, crm[5]),
        # Lower broad vane with teal/cream bardic plumage & barbs
        (21, 6, crm[3]), (22, 6, crm[4]), (23, 5, crm[4]), (23, 6, crm[3]),
        (24, 5, crm[4]), (24, 6, crm[2]), (25, 4, crm[5]), (25, 5, tl[4]), (25, 6, tl[2]),
        (26, 4, crm[4]), (26, 5, tl[4]), (26, 6, tl[2]),
        (27, 4, tl[5]),  (27, 5, tl[3]),
        (28, 4, tl[4]),  (28, 5, tl[2]),
        (29, 4, tl[3]),
        # Notch in feather vane for unmistakable feather silhouette
        (26, 1, (0, 0, 0, 0)),
        (26, 2, crm[0]),
    ]
    for fx, fy, fcol in feather_pixels:
        put(img, fx, fy, fcol)

    # 7. Three bright coins visible inside the upturned hat bowl!
    # Coin 1 (left, x=8..10, y=4..6) - bright gold coin
    put(img, 7, 5, yel[0])
    put(img, 8, 4, yel[1]); put(img, 9, 4, yel[1]); put(img, 10, 4, yel[0])
    put(img, 8, 5, yel[5]); put(img, 9, 5, yel[4]); put(img, 10, 5, yel[2])
    put(img, 8, 6, yel[3]); put(img, 9, 6, yel[2]); put(img, 10, 6, yel[0])

    # Coin 2 (center-left overlapping slightly, x=12..14, y=5..6) - bright gold coin
    put(img, 11, 5, yel[0]); put(img, 11, 6, yel[0])
    put(img, 12, 4, yel[1]); put(img, 13, 4, yel[1]); put(img, 14, 4, yel[0])
    put(img, 12, 5, yel[5]); put(img, 13, 5, yel[4]); put(img, 14, 5, yel[3])
    put(img, 12, 6, yel[4]); put(img, 13, 6, yel[3]); put(img, 14, 6, yel[1])

    # Coin 3 (center-right, x=16..18, y=4..6) - bright gold coin catching top-left glint
    put(img, 15, 5, yel[0])
    put(img, 16, 4, yel[1]); put(img, 17, 4, yel[2]); put(img, 18, 4, yel[0])
    put(img, 16, 5, yel[5]); put(img, 17, 5, yel[4]); put(img, 18, 5, yel[2])
    put(img, 16, 6, yel[3]); put(img, 17, 6, yel[2]); put(img, 18, 6, yel[0])

    # Restore front brim lip pixel where coins tuck behind the curled front edge (y=7)
    hline(img, 7, 15, 7, m[4])
    hline(img, 16, 19, 7, m[3])

    return img


def draw_oak_cribbage_bench():
    """
    fa-oak-cribbage-bench: 48x32 px.
    A backless oak bench has a broad seat between two raised end blocks,
    each pierced by a row of holes with one fist-sized red or blue peg.
    Strict 3/4 top-down:
    - Top planes clearly visible (~38% height): broad oak plank seat (y=11..19),
      flanked by two raised thick oak end blocks (top faces at y=8..17).
    - Each raised end block top face is pierced by neat cribbage peg holes
      (2 parallel tracks / clear rows of dark holes), with one fist-sized RED peg
      standing in the left end block and one fist-sized BLUE peg standing in the right end block.
    - Front face (y=18..29): thick slab thickness, under-seat apron/stretcher rail,
      and stout oak block legs resting on floor with contact shadow.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]        # 0..6 rich oak
    cd = PAL["cedar"]       # 0..6 lighter golden oak highlights
    dw = PAL["darkwood"]    # 0..5 deep recesses & peg holes
    ink = PAL["ink"]        # contact shadows
    red = PAL["red"]        # 0..5 red cribbage peg
    blu = PAL["blue"]       # 0..5 blue cribbage peg
    stl = PAL["steel"]      # iron rivets/bolts if needed

    # 1. Contact shadow on ground (y=28..30, x=2..45)
    fill_rect(img, 3, 29, 13, 30, ink[0])
    fill_rect(img, 34, 29, 44, 30, ink[0])
    hline(img, 2, 45, 29, ink[1])
    hline(img, 4, 43, 30, ink[0])
    hline(img, 13, 34, 28, ink[1])  # Soft shadow under bench span

    # 2. Central broad oak seat (between the two raised end blocks: x=12..35)
    # Top plane of seat: y=11..19 (9 px tall)
    # Front edge & apron of seat: y=20..24 (5 px tall), open under-bench gap y=25..28 with stretcher
    # Back outline of seat
    hline(img, 12, 35, 10, wd[0])

    # Seat Top Plane (y=11..19, x=12..35) - 3 broad horizontal oak planks
    for y in range(11, 20):
        for x in range(12, 36):
            # Base warm oak top light
            if y in (11, 12, 13):
                base = cd[5] if x < 24 else cd[4]
            elif y == 14:
                base = wd[3]  # Plank seam groove 1
            elif y in (15, 16):
                base = cd[4] if x < 28 else wd[6]
            elif y == 17:
                base = wd[3]  # Plank seam groove 2
            else:
                base = cd[5] if y == 19 and x < 30 else wd[6]

            # Shadow cast onto left edge of seat by the raised left end block (light from top-left)
            if x == 13:
                base = wd[3] if y not in (14, 17) else wd[1]
            elif x == 14 and y > 12:
                base = wd[4] if y not in (14, 17) else wd[2]
            put(img, x, y, base)

    # Wood grain accents & knots on broad oak seat
    hline(img, 16, 21, 12, cd[6])
    hline(img, 25, 30, 12, cd[5])
    hline(img, 18, 24, 15, cd[5])
    hline(img, 28, 33, 16, wd[5])
    hline(img, 15, 22, 18, cd[5])
    put(img, 23, 16, wd[4]); put(img, 24, 16, wd[3]); put(img, 25, 16, wd[4])  # subtle oak knot
    put(img, 29, 12, wd[5]); put(img, 30, 12, wd[4])

    # Front lip & front apron of the seat (y=20..24, x=12..35)
    hline(img, 12, 35, 20, wd[1])  # Crisp bevel shadow/edge under top front highlight
    hline(img, 13, 30, 19, cd[5])  # Bright front bevel edge of seat top
    for x in range(13, 35):
        put(img, x, 20, wd[5] if x < 26 else wd[4])
        put(img, x, 21, wd[4] if x < 25 else wd[3])
        put(img, x, 22, wd[2])     # Underside lip recess
        put(img, x, 23, wd[3] if x < 25 else wd[2])  # Thick under-seat stretcher/apron beam
        put(img, x, 24, wd[0])     # Bottom outline of seat apron

    # Lower trestle stretcher bar visible beneath seat connecting the two end blocks (y=26..27)
    hline(img, 13, 34, 25, wd[0])
    hline(img, 13, 34, 26, wd[3])
    hline(img, 13, 34, 27, wd[1])
    hline(img, 13, 34, 28, ink[0])

    # 3. Left & Right Raised End Blocks (heavy solid oak cribbage blocks)
    # Left block: x=3..12. Top face y=7..17, Front/Leg face y=18..29.
    # Right block: x=35..44. Top face y=7..17, Front/Leg face y=18..29.
    for side, (x1, x2) in enumerate([(3, 12), (35, 44)]):
        # Outer silhouette outline in wood[0]
        fill_rect(img, x1, 7, x2, 29, wd[0])

        # Top plane of raised end block (y=8..17, x=x1+1..x2-1 -> 8 px wide, 10 px deep!)
        for y in range(8, 18):
            for x in range(x1 + 1, x2):
                # Top-left lit bevel
                if y == 8 or x == x1 + 1:
                    col = cd[6] if (side == 0 or x < x2 - 2) else cd[5]
                elif x == x2 - 1:
                    col = wd[5]
                elif y == 17:
                    col = cd[5]  # Front bevel highlight
                else:
                    col = cd[4] if side == 0 else wd[6]
                put(img, x, y, col)

        # Subtle vertical end-grain lines on the block top
        vline(img, x1 + 2, 9, 16, cd[5])
        vline(img, x2 - 2, 9, 16, wd[5])

        # Front face of the raised end block & heavy leg pillar (y=18..28)
        hline(img, x1 + 1, x2 - 1, 18, wd[2])  # Front edge crease under top plane
        for y in range(19, 29):
            for x in range(x1 + 1, x2):
                if x == x1 + 1:
                    col = wd[5] if y < 26 else wd[4]
                elif x <= x1 + 4:
                    col = wd[4] if y < 25 else wd[3]
                elif x <= x2 - 2:
                    col = wd[3] if y < 25 else wd[2]
                else:
                    col = wd[2] if y < 25 else wd[1]
                put(img, x, y, col)

        # Mortise-and-tenon oak peg joint & carved foot notch on front of each end block
        # Recessed arch at very bottom of block foot (x1+3..x2-3, y=28..29) so each block has 2 sturdy feet pads
        fill_rect(img, x1 + 4, 28, x2 - 4, 29, ink[1])
        hline(img, x1 + 3, x2 - 3, 27, wd[0])
        # Decorative tenon end protruding slightly on front face (y=21..23)
        fill_rect(img, x1 + 3, 21, x2 - 3, 23, wd[2])
        hline(img, x1 + 3, x2 - 3, 21, wd[5])
        put(img, x1 + 3, 22, wd[4])

        # Inner side wall thickness where raised block rises 3px above the seat (y=8..11)
        if side == 0:
            # Right side of left block (x=12) meets seat at y=11..24
            vline(img, 12, 7, 24, wd[0])
            # Slight inner bevel highlight
            vline(img, 11, 8, 17, wd[5])
        else:
            # Left side of right block (x=35) rises above seat (y=7..10) and faces top-left light
            vline(img, 35, 7, 24, wd[0])
            vline(img, 36, 8, 17, cd[5])

    # 4. Cribbage Rows of Holes pierced into each raised end block top face!
    # Left end block top is x=4..11, y=8..17.
    # Let's pierce two crisp vertical rows of cribbage holes (x=6 and x=9, at y=9, 11, 13, 15)
    # Every hole is unmistakable: darkwood[0] pit with subtle bottom-right rim highlight cd[5].
    hole_ys = [9, 11, 13, 15]
    for hy in hole_ys:
        # Left block rows (x=6, x=9)
        for hx in (6, 9):
            put(img, hx, hy, dw[0])
            put(img, hx, hy + 1, cd[5])
        # Right block rows (x=38, x=41)
        for hx in (38, 41):
            put(img, hx, hy, dw[0])
            put(img, hx, hy + 1, cd[5])

    # Subtle inlaid cribbage track border lines scored around holes on each block
    vline(img, 5, 9, 16, wd[5])
    vline(img, 10, 9, 16, wd[4])
    vline(img, 37, 9, 16, wd[5])
    vline(img, 42, 9, 16, wd[4])

    # 5. Fist-sized Cribbage Pegs!
    # Left end block: ONE fist-sized RED peg inserted into hole (x=6, y=13), standing tall up to y=3!
    # Shadow cast by red peg onto left block top-right (x=8..10, y=12..14)
    put(img, 8, 13, wd[3]); put(img, 9, 13, dw[0]); put(img, 8, 14, wd[4])

    # Red Peg (x=4..8, y=3..13): tapered shaft entering hole at (6,13), collared neck, bulbous fist-sized knob head!
    # Outline in red[0]
    hline(img, 5, 7, 2, red[0])
    fill_rect(img, 4, 3, 8, 7, red[0])
    fill_rect(img, 5, 8, 7, 13, red[0])
    # Peg top plane & spherical knob shading (y=3..7)
    hline(img, 5, 7, 3, red[4])
    put(img, 5, 3, red[5]); put(img, 6, 3, red[5])   # Top-left bright specular highlight
    put(img, 5, 4, red[5]); put(img, 6, 4, red[4]); put(img, 7, 4, red[3])
    put(img, 5, 5, red[4]); put(img, 6, 5, red[3]); put(img, 7, 5, red[2])
    # Turned groove / collar neck (y=6..7)
    put(img, 5, 6, red[2]); put(img, 6, 6, red[1]); put(img, 7, 6, red[1])
    put(img, 5, 7, red[4]); put(img, 6, 7, red[3]); put(img, 7, 7, red[2])
    # Stout cylindrical shaft plunging into hole at y=13 (y=8..12)
    for sy in range(8, 13):
        put(img, 6, sy, red[3] if sy < 11 else red[2])
        # Widen shaft slightly so it reads chunky & fist-sized
        put(img, 5, sy, red[4] if sy < 11 else red[3])
        put(img, 7, sy, red[1])
        put(img, 4, sy, red[0])
        put(img, 8, sy, red[0])
    # Socket base into wood hole at y=13
    put(img, 5, 13, dw[0]); put(img, 6, 13, red[1]); put(img, 7, 13, dw[0])

    # Right end block: ONE fist-sized BLUE peg inserted into hole (x=41, y=11), standing tall up to y=1!
    # Shadow cast by blue peg onto right block top (x=42..43, y=11..12)
    put(img, 42, 11, wd[3]); put(img, 43, 12, wd[3])

    # Blue Peg (x=39..43, y=1..11): bulbous fist-sized knob head + collared stout shaft entering hole at (41,11)
    hline(img, 40, 42, 1, blu[0])
    fill_rect(img, 39, 2, 43, 6, blu[0])
    fill_rect(img, 39, 7, 43, 10, blu[0])
    # Top knob shading (y=2..6)
    put(img, 40, 2, blu[5]); put(img, 41, 2, blu[5]); put(img, 42, 2, blu[4])
    put(img, 40, 3, blu[5]); put(img, 41, 3, blu[4]); put(img, 42, 3, blu[3])
    put(img, 40, 4, blu[4]); put(img, 41, 4, blu[3]); put(img, 42, 4, blu[2])
    # Collar groove (y=5..6)
    put(img, 40, 5, blu[2]); put(img, 41, 5, blu[1]); put(img, 42, 5, blu[1])
    put(img, 40, 6, blu[4]); put(img, 41, 6, blu[3]); put(img, 42, 6, blu[2])
    # Stout shaft (y=7..10)
    for sy in range(7, 11):
        put(img, 40, sy, blu[4] if sy < 10 else blu[3])
        put(img, 41, sy, blu[3] if sy < 10 else blu[2])
        put(img, 42, sy, blu[1])
    # Socket base into hole at y=11
    put(img, 40, 11, dw[0]); put(img, 41, 11, blu[1]); put(img, 42, 11, dw[0])

    return img


def draw_ale_boot_pitcher():
    """
    fa-ale-boot-pitcher: 32x32 px.
    A boot-shaped amber pitcher stands on its thick glass sole,
    with a wide open cuff, a projecting toe and a stout handle behind the calf.
    Orientation:
    - Toe projects left/front-left (x=2..14, y=18..29) so top-left light gleams off the rounded glass instep/toe!
    - Upright shaft/calf stands at x=12..23, y=2..28.
    - Wide open cuff at top (x=11..24, y=2..9) seen in clear 3/4 top-down oval opening (~25-35% top planes: open cuff + top of projecting instep/toe!).
    - Foamy/golden amber ale fills the boot up to mid-upper calf (y=9), showing curved liquid meniscus in 3/4 view!
    - Thick clear/frosted glass sole along bottom (y=26..29, x=3..23) with heel block & toe welt.
    - Stout glass handle behind the calf on the right (x=23..29, y=8..21).
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    org = PAL["orange"]     # 0..5 rich amber ale & amber glass
    yel = PAL["yellow"]     # 0..5 bright golden glow inside amber ale
    gls = PAL["glass"]      # 0..6 thick glass rim, sole & specular refractions
    crm = PAL["cream"]      # 0..6 ale foam ring / bright glass highlights
    ink = PAL["ink"]        # 0..2 contact shadow

    # 1. Contact shadow beneath boot sole (x=3..25, y=28..30)
    hline(img, 5, 23, 30, ink[0])
    hline(img, 3, 24, 29, ink[1])
    hline(img, 4, 25, 28, ink[1])

    # 2. Stout Glass Handle behind the calf (right side: x=22..29, y=8..22)
    # Draw handle first so calf overlaps cleanly
    # Outer loop of stout glass handle: outline in glass[0] / orange[0]
    handle_pts = []
    for y in range(8, 22):
        for x in range(22, 30):
            # Arch equation
            if y in (8, 9) and 22 <= x <= 27:
                handle_pts.append((x, y))
            elif y in (10, 11) and 25 <= x <= 29:
                handle_pts.append((x, y))
            elif 12 <= y <= 17 and 26 <= x <= 29:
                handle_pts.append((x, y))
            elif y in (18, 19) and 25 <= x <= 29:
                handle_pts.append((x, y))
            elif y in (20, 21) and 22 <= x <= 27:
                handle_pts.append((x, y))

    # Outline handle in glass[1]
    hset = set(handle_pts)
    for (hx, hy) in hset:
        is_edge = any((hx + dx, hy + dy) not in hset for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put(img, hx, hy, gls[1])
        else:
            # Thick stout glass handle shading (bright outer left highlight, cool glass core)
            put(img, hx, hy, gls[5] if hy < 13 else gls[4])

    # Extra bright specular highlights along upper-left curve of stout handle
    put(img, 24, 8, gls[1]); put(img, 25, 8, gls[1])
    put(img, 23, 9, gls[6]); put(img, 24, 9, gls[6]); put(img, 25, 9, gls[5])
    put(img, 26, 10, gls[6]); put(img, 27, 11, gls[6]); put(img, 27, 12, gls[5]); put(img, 27, 13, gls[5])
    put(img, 27, 14, gls[4]); put(img, 27, 15, gls[4]); put(img, 27, 16, gls[3])
    put(img, 26, 19, gls[4]); put(img, 24, 20, gls[5]); put(img, 23, 20, gls[4])

    # 3. Boot Body Mask & Silhouette (Calf + Projecting Toe + Thick Sole)
    # Define row spans (x_left, x_right) for y=2..29
    boot_spans = {
        # Wide open flared cuff (y=2..8)
        2: (13, 22),
        3: (11, 24),
        4: (10, 25),
        5: (10, 25),
        6: (10, 25),
        7: (11, 24),
        8: (12, 23),
        # Upper & mid calf narrowing slightly to ankle (y=9..17)
        9: (12, 23),
        10: (12, 23),
        11: (12, 23),
        12: (12, 23),
        13: (12, 23),
        14: (12, 22),
        15: (12, 22),
        16: (11, 22),
        17: (10, 22),
        # Instep sloping forward into projecting rounded toe (y=18..25)
        18: (8, 22),
        19: (6, 23),
        20: (4, 23),
        21: (3, 23),
        22: (2, 23),
        23: (2, 23),
        24: (2, 23),
        25: (2, 23),
        # Thick glass sole & heel (y=26..29)
        26: (2, 23),
        27: (3, 23),
        28: (4, 23),
        29: (6, 13),   # Slight front sole curve; heel also touches y=29 at (17..22)
    }

    # Build exact pixel set for boot body
    bset = set()
    for y, (xl, xr) in boot_spans.items():
        if y == 29:
            for x in range(5, 14):
                bset.add((x, y))
            for x in range(17, 23):
                bset.add((x, y))
        else:
            for x in range(xl, xr + 1):
                bset.add((x, y))

    # Carve subtle arch notch under instep between front sole and heel block at y=28
    for x in (14, 15, 16):
        bset.discard((x, 29))

    # 4. Fill Boot Regions:
    # A) Thick Glass Sole (y=26..29)
    # B) Amber Ale-filled Boot Chamber (y=9..25)
    # C) Wide Open Glass Cuff & Pouring Lip at Top (y=2..9)
    for (x, y) in sorted(bset):
        is_edge = any((x + dx, y + dy) not in bset for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])

        if y >= 26:
            # THICK GLASS SOLE (3/4 view heavy glass base + heel block)
            if is_edge:
                put(img, x, y, gls[0] if (x > 16 or y >= 28) else gls[1])
            elif y == 26:
                # Top plane / welt ledge of thick glass sole refracting amber + bright glass
                put(img, x, y, gls[6] if x < 12 else (gls[5] if x < 19 else gls[4]))
            elif y == 27:
                put(img, x, y, gls[5] if x < 13 else (gls[4] if x < 19 else gls[3]))
            else:
                put(img, x, y, gls[4] if x < 12 else gls[2])
        elif y <= 8:
            # WIDE OPEN CUFF (thick molded glass collar in 3/4 oval perspective)
            if is_edge:
                put(img, x, y, gls[1] if x < 18 else gls[0])
            else:
                put(img, x, y, gls[4])
        else:
            # AMBER PITCHER BODY (amber ale glowing inside thick molded glass)
            if is_edge:
                # Dark amber outline on amber body (orange[0])
                put(img, x, y, org[0])
            else:
                # Shading volume across calf & projecting toe:
                # Top-left light hits instep top plane (y=18..21, x=4..12) and left front of calf (x=13..16)
                if y >= 18 and x <= 12:
                    # Projecting toe & instep!
                    # Upper instep plane (3/4 top surface of toe): bright golden-amber!
                    if (y == 18 and x <= 11) or (y == 19 and x <= 9) or (y == 20 and x <= 7) or (y == 21 and x <= 5):
                        col = yel[4]
                    elif y <= 22 and x <= 10:
                        col = org[4]
                    elif y <= 24:
                        col = org[3]
                    else:
                        col = org[2]
                else:
                    # Calf column (x=12..22, y=9..25)
                    if x <= 14:
                        col = org[4]
                    elif x <= 17:
                        col = yel[3] if 13 <= y <= 21 else org[4]  # Glowing amber core refraction
                    elif x <= 19:
                        col = org[3]
                    elif x <= 20:
                        col = org[2]
                    else:
                        col = org[1]
                put(img, x, y, col)

    # 5. Detail the Wide Open 3/4 Top-Down Cuff (y=2..9, x=10..25)
    # Outer rim oval (y=2..7) with slight pouring spout lip on left (x=10, y=4..5)
    # Back rim highlight
    hline(img, 13, 21, 3, gls[6])
    put(img, 11, 4, gls[6]); put(img, 12, 3, gls[6])
    put(img, 23, 4, gls[5]); put(img, 24, 5, gls[4])

    # Open hollow interior of cuff (x=12..23, y=4..6) showing back wall of glass & ale surface below!
    for y in range(4, 7):
        xl = 13 if y in (4, 6) else 12
        xr = 22 if y in (4, 6) else 23
        for x in range(xl, xr + 1):
            # Inside back wall of open pitcher cuff: darker on top-left interior, lighter on right interior
            if y == 4:
                put(img, x, y, gls[2] if x < 18 else gls[3])
            elif y == 5:
                put(img, x, y, gls[3] if x < 17 else gls[4])
            else:
                # Amber ale frothy meniscus visible right inside bottom of open cuff!
                put(img, x, y, crm[5] if x < 19 else crm[4])

    # Front glass rim arc of wide open cuff wrapping in front of interior (y=7..8)
    hline(img, 12, 19, 7, gls[6])
    hline(img, 20, 23, 7, gls[5])
    put(img, 11, 6, gls[6]); put(img, 11, 5, gls[6])  # Left pouring lip flare
    hline(img, 13, 18, 8, gls[5])
    hline(img, 19, 22, 8, gls[3])
    # Molded glass collar ring just below cuff (y=9)
    hline(img, 13, 18, 9, crm[5])   # Creamy ale foam head visible through glass neck!
    hline(img, 19, 21, 9, crm[4])
    hline(img, 13, 17, 10, crm[6])  # Frothy foam collar inside amber boot
    hline(img, 18, 21, 10, crm[4])
    put(img, 15, 11, crm[5]); put(img, 16, 11, org[4]); put(img, 19, 11, crm[4])

    # 6. Specular Glass Reflections, Thick Glass Wall Edge & Rising Bubbles!
    # Thick glass wall refraction along left edge of calf and over top of projecting toe
    vline(img, 13, 11, 16, crm[6])   # Crisp vertical glass highlight on calf
    put(img, 12, 17, crm[6])
    put(img, 10, 18, crm[6]); put(img, 11, 18, yel[5])
    put(img, 8, 19, crm[6]);  put(img, 9, 19, yel[5])
    put(img, 6, 20, crm[6]);  put(img, 7, 20, yel[5])
    put(img, 4, 21, crm[6]);  put(img, 5, 21, crm[5]); put(img, 5, 22, yel[5])
    put(img, 4, 22, crm[6]);  put(img, 4, 23, yel[4])  # Rounded gleaming toe cap!

    # Right inner glass wall highlight refraction (classic thick glass look)
    vline(img, 21, 11, 24, org[3])
    vline(img, 22, 11, 24, gls[3])  # Thick glass rim edge catching light before dark outline
    vline(img, 23, 19, 25, org[0])  # Re-enforce crisp outer outline

    # Effervescent bubbles inside the amber ale
    put(img, 16, 14, yel[5])
    put(img, 18, 17, yel[5])
    put(img, 15, 20, yel[5])
    put(img, 10, 22, yel[5])
    put(img, 17, 23, yel[4])

    # Crisp sole crease line separating amber chamber from thick glass sole at y=25/26
    hline(img, 3, 14, 25, org[1])
    hline(img, 15, 22, 25, org[0])
    # Extra glass sole vertical flutes/treads for unmistakable thick glass boot sole
    put(img, 6, 27, gls[6]); put(img, 9, 27, gls[6]); put(img, 12, 27, gls[5])
    put(img, 18, 27, gls[5]); put(img, 20, 27, gls[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bards-tip-hat": (draw_bards_tip_hat(), (32, 16)),
        "fa-oak-cribbage-bench": (draw_oak_cribbage_bench(), (48, 32)),
        "fa-ale-boot-pitcher": (draw_ale-boot_pitcher() if False else draw_ale_boot_pitcher(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()