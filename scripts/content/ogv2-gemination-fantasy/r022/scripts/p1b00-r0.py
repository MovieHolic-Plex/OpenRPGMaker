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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, col)


def rect_fill(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put_px(img, x, y, col)


def rect_outline(img, x1, y1, x2, y2, col):
    hline(img, x1, x2, y1, col)
    hline(img, x1, x2, y2, col)
    vline(img, x1, y1, y2, col)
    vline(img, x2, y1, y2, col)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_split_stump():
    """
    fa-split-stump (16x16):
    A squat chestnut stump has a pale cut top split by a deep V that continues down the dark bark front.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    wd = PAL["wood"]
    asph = PAL["asphalt"]

    # Contact shadow at base (y=13..15)
    hline(img, 2, 14, 14, asph[1])
    hline(img, 4, 12, 15, asph[0])
    put_px(img, 1, 13, asph[0])
    put_px(img, 15, 13, asph[0])

    # Squat flaring roots & main bark cylinder silhouette (y=4..13)
    # Left & right bark bounds per row
    bounds = {
        2: (4, 11),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (1, 14),
        13: (1, 14),
    }

    # Fill dark chestnut bark body
    for y in range(5, 14):
        xl, xr = bounds[y]
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 13:
                put_px(img, x, y, dw[0])
            elif x <= 4:
                put_px(img, x, y, dw[4])
            elif x <= 6:
                put_px(img, x, y, dw[3])
            elif x <= 10:
                put_px(img, x, y, dw[2])
            else:
                put_px(img, x, y, dw[1])

    # Bark vertical ridges and root highlights (top-left light source)
    vline(img, 3, 6, 11, dw[5])
    vline(img, 5, 7, 12, dw[4])
    vline(img, 2, 12, 12, dw[4])
    put_px(img, 4, 12, dw[3])
    vline(img, 6, 8, 12, dw[1])
    vline(img, 11, 7, 12, dw[1])
    vline(img, 12, 6, 12, dw[0])
    put_px(img, 13, 12, dw[1])

    # Pale cut top ellipse (3/4 top-down plane: y=1..6, ~38% of stump height)
    top_rows = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (3, 12),
        6: (4, 11),
    }
    for y, (xl, xr) in top_rows.items():
        for x in range(xl, xr + 1):
            # Outer bark rim around the cut top
            if y == 1 or x == xl or x == xr or (y == 6 and (x <= 5 or x >= 10)) or y == 6:
                put_px(img, x, y, dw[2] if (y <= 3 and x <= 7) else dw[0])
            else:
                # Pale heartwood / sapwood cut surface
                if x <= 6 and y <= 3:
                    put_px(img, x, y, cr[5])
                elif x <= 9 and y <= 4:
                    put_px(img, x, y, cr[4])
                else:
                    put_px(img, x, y, cr[3])

    # Clean top-left bark rim highlight & concentric growth ring hint
    hline(img, 5, 8, 1, dw[3])
    hline(img, 9, 10, 1, dw[1])
    put_px(img, 3, 2, dw[3])
    put_px(img, 2, 3, dw[3])
    # Pale cut highlights and growth ring arc
    put_px(img, 4, 3, cr[6])
    put_px(img, 5, 2, cr[6])
    put_px(img, 6, 2, cr[5])
    put_px(img, 5, 4, cr[2])
    put_px(img, 6, 5, cr[2])
    put_px(img, 10, 4, cr[2])
    put_px(img, 11, 3, cr[3])

    # Deep V split across the pale cut top (widening toward front rim and notched back)
    # Back-to-center split into wide front V-cleft
    # Row 2: cleft starts near center-back
    put_px(img, 8, 2, dw[1])
    put_px(img, 7, 2, cr[2])
    # Row 3: widening split on top surface
    put_px(img, 7, 3, dw[0])
    put_px(img, 8, 3, dw[0])
    put_px(img, 6, 3, cr[3])
    put_px(img, 9, 3, cr[2])
    # Row 4: wide V gap in cut top showing inner split wood walls
    put_px(img, 6, 4, wd[4])   # lit right-facing inner wall? Light is top-left, so right wall (x=9) catches light!
    put_px(img, 7, 4, dw[0])
    put_px(img, 8, 4, dw[0])
    put_px(img, 9, 4, cr[5])   # inner split wood catching top-left light
    # Row 5: wide V mouth at front edge of top plane
    put_px(img, 5, 5, cr[2])
    put_px(img, 6, 5, dw[1])   # shaded left inner wall
    put_px(img, 7, 5, dw[0])   # deep void
    put_px(img, 8, 5, dw[0])   # deep void
    put_px(img, 9, 5, wd[5])   # lit right inner split wall
    put_px(img, 10, 5, cr[4])
    # Row 6: front rim broken open by the V-notch
    put_px(img, 5, 6, dw[2])
    put_px(img, 6, 6, dw[0])
    put_px(img, 7, 6, dw[0])
    put_px(img, 8, 6, dw[0])
    put_px(img, 9, 6, wd[4])
    put_px(img, 10, 6, dw[0])

    # Deep V split continuing down the dark bark front (y=7..12), tapering downward to a sharp vertex
    # Row 7..8: wide cleft
    put_px(img, 6, 7, dw[2])
    put_px(img, 7, 7, dw[0])
    put_px(img, 8, 7, dw[0])
    put_px(img, 9, 7, wd[4])

    put_px(img, 6, 8, dw[2])
    put_px(img, 7, 8, dw[0])
    put_px(img, 8, 8, wd[3])
    put_px(img, 9, 8, dw[2])

    # Row 9..10: narrowing crack
    put_px(img, 7, 9, dw[0])
    put_px(img, 8, 9, wd[3])

    put_px(img, 7, 10, dw[0])
    put_px(img, 8, 10, dw[3])

    # Row 11..12: tip of V crack near base
    put_px(img, 7, 11, dw[0])
    put_px(img, 8, 11, dw[2])
    put_px(img, 7, 12, dw[0])

    return img


def draw_field_cooler():
    """
    fa-field-cooler (32x32):
    A low cork-lined pine chest holds two square blue ice blocks under a half-open slab lid,
    with a broad iron clasp centered on its front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cd = PAL["cedar"]      # warm pale pine chest & slab lid
    wd = PAL["wood"]       # darker pine accents / deep recesses
    ck = PAL["straw"]      # warm speckled cork lining
    er = PAL["earth"]      # cork shading
    gl = PAL["glass"]      # translucent blue ice blocks
    bl = PAL["blue"]       # deep blue ice accents
    cw = PAL["coolwhite"]  # frosty specular highlights on ice
    st = PAL["steel"]      # broad iron clasp & hinges
    asph = PAL["asphalt"]  # ground contact shadow

    # 1. Soft opaque contact shadow under chest (y=27..30)
    rect_fill(img, 3, 28, 29, 29, asph[1])
    hline(img, 5, 27, 30, asph[0])
    put_px(img, 2, 28, asph[0])
    put_px(img, 30, 28, asph[0])
    put_px(img, 30, 27, asph[1])

    # 2. Half-open slab lid propped at rear in 3/4 top-down view (y=2..12, x=3..28)
    # Drawn behind/attached to the back rim of the chest so it tilts up at ~50 degrees:
    # We see its thick top slab edge (y=2..4) and its cork-inlaid/framed pine underside (y=5..11),
    # casting slight shade onto the back of the cooler interior while revealing the two square ice blocks clearly!
    # Outer outline of angled half-open slab lid
    # Top bevel/thickness of slab lid (y=2..4)
    hline(img, 5, 26, 2, cd[0])
    hline(img, 4, 27, 3, cd[6])  # bright top-left lit slab top thickness
    put_px(img, 4, 3, cd[0])
    put_px(img, 27, 3, cd[0])
    hline(img, 4, 27, 4, cd[5])
    put_px(img, 3, 4, cd[0])
    put_px(img, 28, 4, cd[0])

    # Front/underside face of tilted half-open slab lid (y=5..11, x=3..28)
    rect_fill(img, 3, 5, 28, 11, cd[3])
    vline(img, 3, 5, 11, cd[0])
    vline(img, 28, 5, 11, cd[0])
    hline(img, 4, 27, 5, wd[1])  # crisp inner step under top slab edge
    # Left pine stile lit, right pine stile shaded
    vline(img, 4, 5, 11, cd[5])
    vline(img, 5, 5, 11, cd[4])
    vline(img, 26, 5, 11, cd[2])
    vline(img, 27, 5, 11, cd[1])

    # Cork insulation panel inset on underside of half-open lid (x=6..25, y=6..10)
    rect_fill(img, 6, 6, 25, 10, ck[2])
    hline(img, 6, 25, 6, er[0])
    vline(img, 6, 6, 10, er[0])
    hline(img, 7, 25, 10, ck[3])
    # Cork speckle texture on lid liner
    cork_dots_lid = [(8, 7, ck[3]), (11, 8, er[1]), (14, 7, ck[4]), (17, 9, er[1]),
                     (20, 7, ck[3]), (23, 8, er[1]), (10, 9, ck[4]), (22, 9, ck[1])]
    for cx, cy, ccol in cork_dots_lid:
        put_px(img, cx, cy, ccol)

    # Upper half of iron clasp latch-keep mounted at center of lid's front lip (x=14..17, y=4..6)
    rect_fill(img, 14, 4, 17, 6, st[0])
    hline(img, 15, 16, 4, st[4])
    hline(img, 15, 16, 5, st[2])

    # Two small iron hinges at the hinge line between lid and chest back rim (y=11..12)
    rect_fill(img, 7, 11, 9, 12, st[1])
    put_px(img, 8, 11, st[3])
    rect_fill(img, 22, 11, 24, 12, st[1])
    put_px(img, 23, 11, st[3])

    # 3. Low Pine Chest Top Plane (3/4 view open rim + cork-lined interior + 2 square blue ice blocks)
    # Chest top plane spans y=11..19 (9 px tall), front face spans y=20..28 (9 px tall) -> 50%/45% clean 3/4 view!
    # Outer pine rim of open chest top (x=2..29, y=11..19)
    rect_fill(img, 2, 11, 29, 19, cd[4])
    rect_outline(img, 2, 11, 29, 19, cd[0])
    # Pine rim lighting (top-left bright, right/bottom warm mid)
    hline(img, 3, 28, 12, cd[5])
    vline(img, 3, 12, 18, cd[6])
    vline(img, 4, 12, 18, cd[5])
    vline(img, 27, 12, 18, cd[3])
    vline(img, 28, 12, 18, cd[2])
    hline(img, 3, 28, 18, cd[5])
    hline(img, 20, 28, 18, cd[4])

    # Cork lining inside the chest rim (x=5..26, y=12..17)
    # Outer cork rim thickness (1-2 px golden-tan cork liner visible all around the cavity)
    rect_fill(img, 5, 12, 26, 17, ck[3])
    hline(img, 5, 26, 12, ck[1])  # back cork rim slightly shaded by half-open lid
    vline(img, 5, 12, 17, ck[2])
    vline(img, 26, 12, 17, ck[4])
    hline(img, 5, 26, 17, ck[4])  # bright front cork lining edge
    # Speckled cork texture on visible rim
    for cx in (6, 10, 15, 19, 24):
        put_px(img, cx, 17, ck[2])
    put_px(img, 5, 14, ck[4])
    put_px(img, 26, 15, ck[2])

    # Deep cork-lined interior cavity (x=6..25, y=13..16)
    rect_fill(img, 6, 13, 25, 16, er[0])
    hline(img, 6, 25, 13, wd[1])  # deep interior shadow at back wall
    # Visible cork floor/wall strip between and beside ice blocks
    vline(img, 6, 14, 16, er[1])
    vline(img, 15, 13, 16, er[0])
    vline(img, 16, 13, 16, er[1])
    vline(img, 25, 14, 16, ck[1])

    # 4. Two Square Blue Ice Blocks nestled side-by-side inside the cork-lined chest
    # Left square ice block: x=7..14 (8 px wide), y=12..16 (5 px tall in 3/4 foreshortening, reading as a thick square block)
    # Right square ice block: x=17..24 (8 px wide), y=12..16 (5 px tall)
    for bx in (7, 17):
        # Outline with dark glass/blue ramp shade (glass[0] / glass[1])
        rect_outline(img, bx, 12, bx + 7, 16, gl[1])
        # Top face of square ice block (y=12..14)
        rect_fill(img, bx + 1, 12, bx + 6, 14, gl[5])
        hline(img, bx + 1, bx + 6, 12, gl[6])          # crisp icy top edge highlight
        vline(img, bx + 1, 12, 14, gl[6])              # crisp icy left edge highlight
        put_px(img, bx + 1, 12, cw[5])                 # pure frosty corner gleam
        put_px(img, bx + 2, 12, cw[4])
        # Subtle diagonal internal refraction streak on top face
        put_px(img, bx + 3, 13, gl[6])
        put_px(img, bx + 4, 13, cw[4])
        put_px(img, bx + 5, 14, gl[4])
        put_px(img, bx + 6, 13, gl[4])
        # Front vertical face of ice block peeking above front cork liner (y=15..16)
        hline(img, bx + 1, bx + 6, 15, gl[4])
        hline(img, bx + 1, bx + 6, 16, bl[3])
        put_px(img, bx + 1, 15, gl[5])
        put_px(img, bx + 6, 16, bl[2])
        # Bottom-right corner deeper outline
        put_px(img, bx + 7, 15, gl[0])
        put_px(img, bx + 7, 16, gl[0])
        hline(img, bx + 1, bx + 6, 17, ck[4])  # front cork rim cleanly overlaps very bottom of cavity

    # Re-establish front pine lip & cork edge cleanly along y=17..19 so blocks sit *inside* the chest
    hline(img, 5, 26, 17, ck[4])
    for cx in (7, 11, 15, 20, 24):
        put_px(img, cx, 17, ck[2])
    put_px(img, 5, 17, ck[2])
    put_px(img, 26, 17, ck[2])
    hline(img, 3, 18, 18, cd[6])
    hline(img, 19, 28, 18, cd[4])
    hline(img, 2, 29, 19, cd[0])  # crisp front lip seam between top rim and front chest wall

    # 5. Low Pine Chest Front Face (x=2..29, y=20..28)
    rect_fill(img, 2, 20, 29, 28, cd[3])
    rect_outline(img, 2, 20, 29, 28, cd[0])

    # Horizontal pine plank seam across front wall (y=24)
    hline(img, 3, 28, 24, cd[1])
    hline(img, 3, 25, 20, cd[4])  # upper plank top highlight
    hline(img, 3, 24, 25, cd[4])  # lower plank top highlight
    hline(img, 3, 28, 27, cd[2])  # lower plank bottom shade

    # Corner vertical pine posts / joinery (x=3..4 on left lit, x=27..28 on right shaded)
    rect_fill(img, 3, 20, 4, 27, cd[5])
    vline(img, 4, 20, 27, cd[4])
    vline(img, 5, 20, 27, cd[2])
    rect_fill(img, 27, 20, 28, 27, cd[1])
    vline(img, 27, 20, 27, cd[2])
    vline(img, 26, 20, 27, cd[2])

    # Subtle wood grain knots on pine planks
    put_px(img, 8, 22, cd[2])
    put_px(img, 9, 22, cd[2])
    put_px(img, 22, 22, cd[2])
    put_px(img, 10, 26, cd[2])
    put_px(img, 23, 26, cd[1])

    # 6. Broad Iron Clasp centered on the chest front (x=12..19, y=18..26)
    # Cast shadow right/below clasp onto pine front
    vline(img, 20, 20, 26, cd[1])
    hline(img, 13, 20, 26, cd[1])

    # Broad iron escutcheon plate & hinged hasp strap (8 px wide: x=12..19, y=19..25)
    rect_fill(img, 12, 19, 19, 25, st[2])
    rect_outline(img, 12, 19, 19, 25, st[0])

    # Top-left metallic highlight on broad iron plate
    hline(img, 13, 18, 19, st[4])
    hline(img, 13, 17, 20, st[4])
    vline(img, 13, 20, 24, st[4])
    put_px(img, 13, 20, st[5])  # bright specular corner
    # Right/bottom metallic shading
    vline(img, 18, 21, 24, st[1])
    hline(img, 14, 18, 24, st[1])

    # Center raised hasp tongue / padlock staple (x=15..16, y=21..24)
    rect_fill(img, 15, 21, 16, 23, st[0])
    put_px(img, 15, 21, st[5])
    put_px(img, 16, 21, st[3])
    put_px(img, 15, 22, st[4])
    put_px(img, 16, 22, st[1])

    # Corner iron rivets on broad clasp
    put_px(img, 13, 23, st[5])
    put_px(img, 18, 20, st[3])
    put_px(img, 18, 23, st[2])

    return img


def draw_ring_toss_set():
    """
    fa-ring-toss-set (32x32):
    A thick red peg rises from a square oak base with beveled front corners,
    and two heavy straw rings overlap its near edge.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = PAL["wood"]      # rich warm oak base
    flw = PAL["floorwood"] # bright golden-oak bevel highlights
    rd = PAL["red"]        # thick painted red peg
    st = PAL["straw"]      # heavy twisted straw rings
    yl = PAL["yellow"]     # warm straw twine accent
    asph = PAL["asphalt"]  # soft contact shadow

    # 1. Soft opaque contact shadow under the oak base and overhanging straw rings (y=25..30)
    rect_fill(img, 4, 26, 27, 28, asph[1])
    hline(img, 6, 25, 29, asph[0])
    # Extra shadow lobes under the two front overlapping straw rings
    hline(img, 3, 26, 28, asph[1])
    hline(img, 5, 24, 30, asph[0])
    put_px(img, 2, 27, asph[0])
    put_px(img, 28, 27, asph[0])

    # 2. Square Oak Base with Beveled Front Corners in 3/4 Top-Down View
    # Perspective foreshortened square base:
    # Back edge at y=13 (x=6..25, width 20)
    # Side edges angle slightly outward (perspective/3/4 block) or straight square block:
    # Let's make a crisp 3/4 square oak slab:
    # Top face spans y=13..22 (10 px tall), x=4..27 (24 px wide)
    # Back corners have subtle 1px chamfer, FRONT corners have bold 4px 45-degree beveled corners!
    # Front vertical thickness spans y=23..26 (4 px thick solid oak slab), showing 3 distinct front facets:
    #   - Left beveled corner face (x=4..8)
    #   - Center front face (x=8..23)
    #   - Right beveled corner face (x=23..27)

    # Top face horizontal bounds per row y=13..22:
    top_bounds = {
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),   # bevel starts below row 18 on front-left & front-right corners!
        19: (5, 26),   # 4px beveled front corners: x_left steps 5,6,7,8; x_right steps 26,25,24,23
        20: (6, 25),
        21: (7, 24),
        22: (8, 23),
    }

    # Draw oak base top surface
    for y, (xl, xr) in top_bounds.items():
        for x in range(xl, xr + 1):
            if y == 13 or x == xl or x == xr:
                put_px(img, x, y, oak[0])
            else:
                # Top-left to bottom-right warm oak lighting gradient + subtle plank grain
                if x + y < 26:
                    col = oak[6]
                elif x + y < 34:
                    col = oak[5]
                else:
                    col = oak[4]
                put_px(img, x, y, col)

    # Oak wood grain lines across top face
    hline(img, 6, 13, 15, oak[5])
    hline(img, 18, 25, 15, oak[4])
    hline(img, 5, 11, 17, oak[4])
    hline(img, 19, 26, 18, oak[3])
    hline(img, 8, 22, 20, oak[4])

    # Crisp top-left bevel highlight along back/left edge and front-left bevel crease
    hline(img, 6, 20, 14, flw[5])
    vline(img, 5, 14, 18, flw[5])
    # Highlight along front edge of top plane (y=22, x=9..22) and diagonal bevel ridges
    hline(img, 9, 18, 22, oak[6])
    hline(img, 19, 22, 22, oak[5])
    for i in range(4):
        put_px(img, 5 + i, 18 + i, flw[5])   # lit front-left bevel top ridge
        put_px(img, 26 - i, 18 + i, oak[4])  # shaded front-right bevel top ridge

    # Draw oak base front & beveled vertical side faces (thickness = 4 px below top edge)
    # Left beveled corner face: columns x=4..8 stepping diagonally down from y=18..22
    for i, x in enumerate(range(4, 8)):
        y_top = 19 + i
        y_bot = 23 + i
        for y in range(y_top, y_bot + 1):
            if x == 4 or y == y_bot:
                put_px(img, x, y, oak[0])
            else:
                # Left bevel faces bottom-left -> catches warm light!
                put_px(img, x, y, oak[5] if y == y_top else oak[4])

    # Center front vertical face: x=8..23, y=23..26
    for y in range(23, 27):
        for x in range(8, 24):
            if y == 26:
                put_px(img, x, y, oak[0])
            elif x == 8:
                put_px(img, x, y, oak[4])  # vertical crease edge between left bevel and center front
            elif x == 23:
                put_px(img, x, y, oak[1])  # vertical crease edge between center front and right bevel
            elif y == 23:
                put_px(img, x, y, oak[4] if x < 17 else oak[3])
            else:
                put_px(img, x, y, oak[3] if x < 16 else oak[2])

    # Right beveled corner face: columns x=24..27 stepping diagonally up from y=22..19
    for i, x in enumerate(range(24, 28)):
        y_top = 22 - i
        y_bot = 26 - i
        for y in range(y_top, y_bot + 1):
            if x == 27 or y == y_bot:
                put_px(img, x, y, oak[0])
            else:
                # Right bevel faces bottom-right -> deep shadow
                put_px(img, x, y, oak[2] if y == y_top else oak[1])

    # 3. Cast Shadow from Thick Red Peg onto Oak Base Top (to the bottom-right of peg center x=15..16, y=17)
    rect_fill(img, 18, 16, 22, 18, oak[3])
    hline(img, 18, 21, 17, oak[2])
    put_px(img, 22, 17, oak[3])

    # 4. Thick Red Peg rising vertically from center of Square Oak Base
    # Peg footprint centered at x=13..18 (6 px thick!), base seated at y=17..18, rising up to rounded top at y=2..4
    # Seated wood-socket shadow ring around peg base (y=17..18)
    hline(img, 13, 18, 18, rd[0])
    put_px(img, 12, 17, oak[2])
    put_px(img, 19, 17, oak[1])

    # Peg cylindrical body (x=13..18, y=4..17)
    for y in range(4, 18):
        put_px(img, 13, y, rd[0])  # left dark red outline
        put_px(img, 14, y, rd[4])  # lit left side
        put_px(img, 15, y, rd[5])  # bright highlight column (top-left light)
        put_px(img, 16, y, rd[3])  # mid red core
        put_px(img, 17, y, rd[2])  # shaded right side
        put_px(img, 18, y, rd[0])  # right dark red outline

    # Curved base bottom edge of peg at y=17..18
    put_px(img, 14, 17, rd[3])
    put_px(img, 15, 17, rd[4])
    put_px(img, 16, 17, rd[2])
    put_px(img, 17, 17, rd[1])
    hline(img, 14, 17, 18, rd[0])

    # Peg top 3/4 circular cap / chamfered dome (y=2..5)
    hline(img, 14, 17, 2, rd[0])
    put_px(img, 13, 3, rd[0])
    put_px(img, 14, 3, rd[5])
    put_px(img, 15, 3, rd[5])
    put_px(img, 16, 3, rd[4])
    put_px(img, 17, 3, rd[3])
    put_px(img, 18, 3, rd[0])

    put_px(img, 14, 4, rd[5])
    put_px(img, 15, 4, rd[4])
    put_px(img, 16, 4, rd[4])
    put_px(img, 17, 4, rd[3])
    # Subtle rim groove below rounded cap at y=5
    put_px(img, 14, 5, rd[3])
    put_px(img, 15, 5, rd[4])
    put_px(img, 16, 5, rd[2])
    put_px(img, 17, 5, rd[1])

    # 5. Two Heavy Straw Rings overlapping the oak base's near edge (and overlapping each other slightly)
    # Near edge of oak base is at y=22..26.
    # Helper to draw a thick, braided 3/4 elliptical straw torus ring with clean hollow center,
    # contact shadow on oak/ground, outline in straw[0], and twisted rope texture.
    def draw_straw_ring(cx, cy, rx_out, ry_out, rx_in, ry_in):
        # First add a subtle dark drop shadow 1px below-right onto existing opaque pixels
        for y in range(int(cy - ry_out) - 1, int(cy + ry_out) + 3):
            for x in range(int(cx - rx_out) - 1, int(cx + rx_out) + 3):
                dx = (x - (cx + 0.5)) / rx_out
                dy = (y - (cy + 1.0)) / ry_out
                d_out = dx * dx + dy * dy
                dxi = (x - (cx + 0.5)) / rx_in
                dyi = (y - (cy + 1.0)) / ry_in
                d_in = dxi * dxi + dyi * dyi
                if d_out <= 1.05 and d_in >= 0.92:
                    if 0 <= x < 32 and 0 <= y < 32:
                        cur = img.getpixel((x, y))
                        if cur[3] == 255:
                            # Darken underlying oak or shadow slightly
                            if cur in oak:
                                put_px(img, x, y, oak[1])

        # Rasterize heavy torus body
        ring_pixels = set()
        for y in range(int(cy - ry_out) - 2, int(cy + ry_out) + 3):
            for x in range(int(cx - rx_out) - 2, int(cx + rx_out) + 3):
                dx = (x - cx) / rx_out
                dy = (y - cy) / ry_out
                d_out = dx * dx + dy * dy
                dxi = (x - cx) / rx_in
                dyi = (y - cy) / ry_in
                d_in = dxi * dxi + dyi * dyi
                if d_out <= 1.0 and d_in >= 1.0:
                    ring_pixels.add((x, y))

        # Colorize outline vs interior twisted straw shading
        for (x, y) in ring_pixels:
            # Check 4-neighbors to detect boundary pixels of the torus
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in ring_pixels:
                    is_edge = True
                    break

            if is_edge:
                # Top-left outer edge slightly softer dark straw[1] vs bottom-right crisp straw[0]
                if y < cy - 1 and x < cx:
                    put_px(img, x, y, st[0])
                else:
                    put_px(img, x, y, st[0])
            else:
                # Twisted heavy straw shading: top-left bright, diagonal rope twists!
                twist = (x + y * 2) % 3
                rel_light = (cx - x) * 0.6 + (cy - y) * 1.1
                if rel_light > 2.2:
                    col = st[5] if twist != 0 else st[4]
                elif rel_light > -0.8:
                    col = st[4] if twist == 1 else (yl[3] if twist == 2 else st[3])
                elif rel_light > -3.5:
                    col = st[3] if twist == 1 else st[2]
                else:
                    col = st[2] if twist == 1 else st[1]
                put_px(img, x, y, col)

    # Ring 1 (Left-front heavy straw ring): rests across the left-near edge of the oak base (y=19..28)
    # Overlaps the beveled front-left / near edge (y=22..26), showing oak inside its center hole!
    draw_straw_ring(cx=10.0, cy=23.5, rx_out=6.8, ry_out=4.6, rx_in=3.1, ry_in=1.7)

    # Red binding whipping wrap on Ring 1 (classic straw ring toss detail, 2px band on left side)
    put_px(img, 5, 23, rd[3])
    put_px(img, 6, 23, rd[4])
    put_px(img, 5, 24, rd[2])
    put_px(img, 6, 24, rd[3])

    # Ring 2 (Right-front heavy straw ring): overlaps the oak base's near edge AND overlaps Ring 1's right side!
    draw_straw_ring(cx=19.5, cy=24.5, rx_out=6.8, ry_out=4.6, rx_in=3.1, ry_in=1.7)

    # Red binding whipping wrap on Ring 2 (2px band on front-right arc)
    put_px(img, 23, 25, rd[3])
    put_px(img, 24, 25, rd[2])
    put_px(img, 22, 26, rd[4])
    put_px(img, 23, 26, rd[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-stump", (16, 16), draw_split_stump()),
        ("fa-field-cooler", (32, 32), draw_field_cooler()),
        ("fa-ring-toss-set", (32, 32), draw_ring_toss_set()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()