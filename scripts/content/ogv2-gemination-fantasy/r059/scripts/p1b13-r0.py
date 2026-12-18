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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def inner_border(coord_set):
    border = set()
    for x, y in coord_set:
        if (
            (x - 1, y) not in coord_set
            or (x + 1, y) not in coord_set
            or (x, y - 1) not in coord_set
            or (x, y + 1) not in coord_set
        ):
            border.add((x, y))
    return border


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_folded_earflap_cap():
    """32x16: Russet fur cap resting crown-up with broad cream forehead flap and two square earflaps spread flat."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    russet = PAL["aka"]
    cream = PAL["cream"]
    cord = PAL["darkwood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Contact shadow underneath cap and flat earflaps
    hline(img, 3, 28, 14, pave[0])
    hline(img, 5, 26, 14, ink[0])
    hline(img, 9, 22, 14, ink[0])
    put(img, 2, 13, pave[0])
    put(img, 29, 13, pave[0])

    # 2. Small leather tie tabs at outer tips of the square earflaps
    put(img, 1, 9, cord[3])
    put(img, 1, 10, cord[0])
    put(img, 30, 9, cord[2])
    put(img, 30, 10, cord[0])

    # 3. Two square earflaps spread flat to either side (x=2..9 and x=22..29, y=6..13)
    # Left square earflap: flat russet top plane (y=6..11) + cream shearling under-lining edge (y=12..13)
    draw.rectangle([2, 6, 9, 11], fill=russet[4])
    hline(img, 2, 8, 6, russet[0])
    vline(img, 2, 6, 11, russet[0])
    # Top-left lit fur tufts on left earflap
    hline(img, 3, 6, 7, russet[5])
    put(img, 4, 7, russet[6])
    put(img, 5, 7, russet[6])
    put(img, 3, 8, russet[5])
    put(img, 6, 8, russet[5])
    hline(img, 3, 7, 10, russet[3])
    hline(img, 3, 8, 11, russet[2])
    put(img, 2, 11, russet[0])
    # Fold crease where left earflap joins cap crown
    vline(img, 8, 7, 11, russet[2])
    put(img, 8, 9, russet[1])
    put(img, 8, 10, russet[1])
    # Cream lining front thickness of left earflap
    hline(img, 3, 8, 12, cream[4])
    put(img, 3, 12, cream[5])
    put(img, 5, 12, cream[3])
    put(img, 7, 12, cream[3])
    put(img, 2, 12, cream[0])
    hline(img, 2, 8, 13, cream[0])

    # Right square earflap: flat russet top plane (y=6..11), shaded slightly darker on right
    draw.rectangle([22, 6, 29, 11], fill=russet[3])
    hline(img, 23, 29, 6, russet[0])
    vline(img, 29, 6, 11, russet[0])
    # Fur texture and crown-cast shadow on right earflap
    vline(img, 23, 7, 11, russet[1])
    put(img, 24, 7, russet[4])
    put(img, 25, 7, russet[5])
    put(img, 26, 7, russet[4])
    put(img, 25, 8, russet[4])
    put(img, 27, 8, russet[4])
    hline(img, 24, 28, 10, russet[2])
    hline(img, 23, 28, 11, russet[1])
    put(img, 29, 11, russet[0])
    # Cream lining front thickness of right earflap
    hline(img, 23, 28, 12, cream[3])
    put(img, 25, 12, cream[4])
    put(img, 27, 12, cream[2])
    put(img, 28, 12, cream[2])
    put(img, 29, 12, cream[0])
    hline(img, 23, 29, 13, cream[0])

    # 4. Russet fur crown (crown-up dome: top plane y=1..6, side cheeks x=8..9 and x=22..23 down to y=12)
    crown_spans = {
        1: (12, 19),
        2: (10, 21),
        3: (9, 22),
        4: (8, 23),
        5: (8, 23),
        6: (8, 23),
        7: (8, 23),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (9, 22),
    }
    crown_coords = set()
    for y, (x1, x2) in crown_spans.items():
        for x in range(x1, x2 + 1):
            crown_coords.add((x, y))
    # Subtle furry tuft silhouette bumps on top crown
    crown_coords.add((11, 1))
    crown_coords.add((15, 1))
    crown_coords.add((20, 1))

    crown_border = inner_border(crown_coords)
    for x, y in crown_coords:
        if (x, y) in crown_border:
            put(img, x, y, russet[0])
        else:
            # 3/4 top-left lighting across dome
            d = (x - 12.0) * 0.45 + (y - 2.5) * 0.75
            if d < 1.5:
                col = russet[5]
            elif d < 3.6:
                col = russet[4]
            elif d < 5.6:
                col = russet[3]
            else:
                col = russet[2]
            put(img, x, y, col)

    # Crown fur tuft highlights, panel seam, and tuck crease behind forehead flap
    for hx, hy in [(12, 2), (13, 2), (11, 3), (12, 3), (14, 3), (10, 4), (13, 4)]:
        put(img, hx, hy, russet[6])
    for mx, my in [(15, 2), (16, 2), (14, 4), (17, 3), (15, 4)]:
        put(img, mx, my, russet[5])
    # Subtle 4-panel crown seam
    for sx, sy in [(16, 2), (16, 3), (16, 4), (13, 3), (18, 3), (19, 4)]:
        put(img, sx, sy, russet[3])
    # Shaded right cheek of crown
    for y in range(5, 12):
        put(img, 22, y, russet[2] if y < 8 else russet[1])
        put(img, 21, y, russet[2])
    # Lit left cheek of crown
    for y in range(5, 12):
        put(img, 9, y, russet[4] if y < 9 else russet[3])
    # Deep crease behind forehead flap
    hline(img, 10, 21, 5, russet[2])
    put(img, 11, 5, russet[4])
    put(img, 12, 5, russet[4])
    put(img, 19, 5, russet[1])
    put(img, 20, 5, russet[1])

    # 5. Broad cream forehead flap folded across the front (x=9..22, y=6..13)
    flap_coords = set()
    for y in range(6, 14):
        for x in range(9, 23):
            if (y == 6 or y == 13) and (x == 9 or x == 22):
                continue
            flap_coords.add((x, y))

    flap_border = inner_border(flap_coords)
    for x, y in flap_coords:
        if (x, y) in flap_border:
            put(img, x, y, cream[0])
        elif y == 7:
            # Top thickness plane of the upright fur forehead flap
            put(img, x, y, cream[6] if x <= 16 else cream[5])
        elif y == 8:
            put(img, x, y, cream[5] if x <= 17 else cream[4])
        elif y <= 10:
            put(img, x, y, cream[5] if x <= 13 else (cream[4] if x <= 19 else cream[3]))
        elif y == 11:
            put(img, x, y, cream[4] if x <= 15 else (cream[3] if x <= 19 else cream[2]))
        else:
            put(img, x, y, cream[3] if x <= 14 else (cream[2] if x <= 19 else cream[1]))

    # Curly cream fleece clusters on the broad forehead flap
    for hx, hy in [(11, 8), (12, 8), (15, 8), (11, 9), (14, 9)]:
        put(img, hx, hy, cream[6])
    for sx, sy in [(13, 8), (16, 9), (12, 10), (15, 10), (18, 9), (17, 11), (13, 11)]:
        put(img, sx, sy, cream[3])
    for lx, ly in [(13, 9), (16, 10), (18, 10), (14, 11)]:
        put(img, lx, ly, cream[5])

    return img


def make_hydrangea_mask(cx, cy, rx, ry, phase):
    coords = set()
    for y in range(32):
        for x in range(32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            # Scalloped 7-lobe panicle perimeter
            scallop = 1.0 + 0.065 * math.cos(7.0 * ang + phase)
            if dx * dx + dy * dy <= scallop * scallop:
                coords.add((x, y))
    return coords


def paint_hydrangea_head(img, mask, cx, cy, rx, ry, snow_cut_fn, extra_snow):
    tan = PAL["cedar"]
    snow = PAL["coolwhite"]

    snow_coords = set()
    tan_coords = set()
    for x, y in mask:
        if y <= snow_cut_fn(x):
            snow_coords.add((x, y))
        else:
            tan_coords.add((x, y))

    # Paint papery tan hydrangea head
    tan_border = inner_border(tan_coords)
    for x, y in tan_coords:
        # Outer boundary of the whole head gets tan[0]; internal seam below snow gets cast shadow tan[1]
        is_outer = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_outer:
            put(img, x, y, tan[0])
        elif (x, y - 1) in snow_coords:
            put(img, x, y, tan[1])
        else:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            lit = -0.55 * nx - 0.65 * ny
            if lit > 0.22:
                col = tan[5]
            elif lit > -0.08:
                col = tan[4]
            elif lit > -0.38:
                col = tan[3]
            else:
                col = tan[2]
            put(img, x, y, col)

    # Stamp distinct 4-petal papery florets across the interior of the tan portion
    interior_tan = {
        p for p in tan_coords
        if (p[0] - 1, p[1]) in mask
        and (p[0] + 1, p[1]) in mask
        and (p[0], p[1] - 1) in tan_coords
        and (p[0], p[1] + 1) in mask
    }
    ix0 = int(round(cx))
    iy0 = int(round(cy))
    floret_centers = [
        (ix0 - 3, iy0 + 1),
        (ix0, iy0 + 1),
        (ix0 + 3, iy0 + 2),
        (ix0 - 2, iy0 + 3),
        (ix0 + 1, iy0 + 3),
    ]
    for fx, fy in floret_centers:
        if (fx, fy) in interior_tan:
            nx = (fx - cx) / rx
            put(img, fx, fy, tan[1] if nx > 0.1 else tan[2])
            if (fx - 1, fy) in interior_tan:
                put(img, fx - 1, fy, tan[6] if nx < -0.1 else tan[5])
            if (fx, fy - 1) in interior_tan:
                put(img, fx, fy - 1, tan[6] if nx < 0.0 else tan[5])
            if (fx + 1, fy) in interior_tan:
                put(img, fx + 1, fy, tan[3] if nx > 0.0 else tan[4])
            if (fx, fy + 1) in interior_tan:
                put(img, fx, fy + 1, tan[2] if nx > 0.1 else tan[3])

    # Paint uneven snow cap on top plane
    snow_border = inner_border(snow_coords)
    for x, y in snow_coords:
        is_outer = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        is_lip = (x, y + 1) in tan_coords
        nx = (x - cx) / rx
        if is_outer and not is_lip:
            put(img, x, y, snow[0])
        elif is_outer and is_lip:
            put(img, x, y, snow[0])
        elif is_lip:
            put(img, x, y, snow[2] if nx < 0.2 else snow[1])
        else:
            if nx < -0.15:
                col = snow[5]
            elif nx < 0.30:
                col = snow[4]
            else:
                col = snow[3]
            if (x, y - 1) in snow_border and nx < 0.25:
                col = snow[5]
            put(img, x, y, col)

    # Small stray snow flecks on lower petals
    for sx, sy, sc in extra_snow:
        if (sx, sy) in interior_tan:
            put(img, sx, sy, snow[sc])


def draw_thick_stem(img, points):
    """Draws a 3px-wide shaded dark woody stem along integer center points."""
    dw = PAL["darkwood"]
    body = set()
    left_lit = set()
    right_shd = set()
    for x, y in points:
        body.add((x - 1, y))
        body.add((x, y))
        body.add((x + 1, y))
        left_lit.add((x, y))
        right_shd.add((x + 1, y))
    border = inner_border(body)
    for x, y in body:
        if (x, y) in border and (x - 1, y) not in body:
            put(img, x, y, dw[0])
        elif (x, y) in border and (x + 1, y) not in body:
            put(img, x, y, dw[0])
        elif (x, y) in border and ((x, y - 1) not in body or (x, y + 1) not in body):
            put(img, x, y, dw[0])
        elif (x, y) in left_lit:
            put(img, x, y, dw[4] if (y % 3 != 0) else dw[3])
        elif (x, y) in right_shd:
            put(img, x, y, dw[2])
        else:
            put(img, x, y, dw[3])


def draw_frosted_hydrangea_heads():
    """32x32: Three large papery tan hydrangea heads with uneven snow caps, clear gap, and dark forked stems beneath."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    snow = PAL["coolwhite"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow and small winter root clump at base (y=28..30)
    hline(img, 10, 21, 30, pave[0])
    hline(img, 12, 19, 30, ink[0])
    hline(img, 11, 20, 29, ink[0])
    put(img, 10, 29, pave[0])
    put(img, 21, 29, pave[0])

    # 2. Dark forked woody stems beneath, rising to each of the 3 separated heads
    # Main trunk + central vertical stem going up through the center gap to Top Head
    center_pts = [(15, y) for y in range(11, 30)]
    # Left forked branch curving from trunk (14,26) out to Left Head (6,21)
    left_pts = [
        (14, 27), (13, 26), (12, 26), (11, 25), (10, 25),
        (9, 24), (8, 23), (7, 22), (6, 21),
    ]
    # Right forked branch curving from trunk (16,25) out to Right Head (25,21)
    right_pts = [
        (16, 26), (17, 25), (18, 25), (19, 24), (20, 24),
        (21, 23), (22, 23), (23, 22), (24, 21),
    ]
    draw_thick_stem(img, left_pts + right_pts + center_pts)

    # Ensure crisp bark core highlights along all 3 forks so the Y-junctions read cleanly
    for x, y in [(15, y) for y in range(12, 29)]:
        put(img, x, y, dw[4] if y % 4 != 0 else dw[5])
        put(img, x + 1, y, dw[2])
    for x, y in [(13, 26), (11, 25), (9, 24), (8, 23), (7, 22)]:
        put(img, x, y, dw[4])
        put(img, x, y + 1, dw[1])
    for x, y in [(17, 25), (19, 24), (21, 23), (23, 22), (24, 21)]:
        put(img, x, y, dw[3])
        put(img, x + 1, y, dw[1])

    # Small forked pedicels right beneath each head + dry winter twig nodes
    for px, py, c in [
        # Under Top Head (in clear gap y=10..12)
        (13, 11, 0), (14, 11, 4), (17, 11, 0), (16, 11, 2),
        # Under Left Head
        (4, 22, 0), (5, 22, 3), (9, 22, 2), (10, 22, 0),
        # Under Right Head
        (22, 21, 3), (21, 21, 0), (26, 21, 2), (27, 21, 0),
        # Dry winter bud spurs on lower forks
        (9, 26, 0), (10, 26, 2),
        (21, 25, 2), (22, 25, 0),
    ]:
        put(img, px, py, dw[c])

    # Tiny snow tuft nestled at base of forked trunk
    for sx, sy, sc in [
        (11, 28, 0), (12, 28, 4), (13, 28, 5), (14, 28, 3),
        (12, 29, 2), (13, 29, 3), (17, 28, 3), (18, 28, 0),
    ]:
        put(img, sx, sy, snow[sc])

    # 3. Three large globular hydrangea heads with a verified clear gap (>=2px) between every pair
    head_top = make_hydrangea_mask(15.0, 5.5, 6.2, 4.6, 0.4)
    head_left = make_hydrangea_mask(6.4, 17.3, 5.6, 5.0, 1.7)
    head_right = make_hydrangea_mask(24.6, 16.8, 5.6, 5.0, 2.9)

    # Uneven snow cap profile functions for each head
    def snow_top(x):
        table = {
            9: 5, 10: 5, 11: 6, 12: 6, 13: 5, 14: 4,
            15: 4, 16: 5, 17: 5, 18: 5, 19: 4, 20: 4, 21: 4,
        }
        return table.get(x, 4)

    def snow_left(x):
        table = {
            1: 16, 2: 17, 3: 17, 4: 17, 5: 16, 6: 15,
            7: 15, 8: 16, 9: 16, 10: 15, 11: 15, 12: 15,
        }
        return table.get(x, 15)

    def snow_right(x):
        table = {
            19: 15, 20: 15, 21: 16, 22: 16, 23: 15, 24: 14,
            25: 15, 26: 16, 27: 15, 28: 14, 29: 14, 30: 14,
        }
        return table.get(x, 15)

    paint_hydrangea_head(img, head_top, 15.0, 5.5, 6.2, 4.6, snow_top, [(14, 6, 4), (18, 6, 3)])
    paint_hydrangea_head(img, head_left, 6.4, 17.3, 5.6, 5.0, snow_left, [(6, 17, 4), (4, 19, 3)])
    paint_hydrangea_head(img, head_right, 24.6, 16.8, 5.6, 5.0, snow_right, [(24, 16, 4), (27, 17, 3)])

    return img


def draw_snowy_sunflower_feeder():
    """32x32: Broad sunflower seed head tilted in a forked wooden stand, dark oval center beneath thick snow lip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    seeds = PAL["kuro"]
    snow = PAL["coolwhite"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow (y=29..30)
    hline(img, 7, 24, 30, pave[0])
    hline(img, 9, 22, 30, ink[0])
    hline(img, 7, 24, 29, ink[0])
    put(img, 6, 29, pave[0])
    put(img, 25, 29, pave[0])

    # 2. Sturdy rustic wooden stand base (3/4 top plane y=25..26, front face y=27..28, x=8..23)
    base_coords = set()
    for y in range(25, 29):
        for x in range(8, 24):
            if y == 25 and (x == 8 or x == 23):
                continue
            if y == 28 and (x == 8 or x == 23):
                continue
            base_coords.add((x, y))
    base_border = inner_border(base_coords)
    for x, y in base_coords:
        if (x, y) in base_border:
            put(img, x, y, wood[0])
        elif y == 26:
            # 3/4 top plane of wooden stand base
            put(img, x, y, wood[5] if x <= 14 else (wood[4] if x <= 19 else wood[3]))
        else:
            # Front vertical grain of wooden base block
            put(img, x, y, wood[3] if x <= 13 else (wood[2] if x <= 19 else wood[1]))
    put(img, 10, 26, wood[6])
    put(img, 11, 26, wood[6])

    # Small drift of snow + two fallen black-oil seeds on top of the stand base
    for sx, sy, sc in [(9, 25, 0), (10, 25, 4), (11, 25, 5), (12, 25, 0), (10, 26, 3), (11, 26, 4)]:
        put(img, sx, sy, snow[sc])
    put(img, 20, 26, seeds[0])
    put(img, 21, 26, seeds[3])

    # 3. Stout wooden stem & wide Y-fork arms cradling the broad sunflower head
    fork_coords = set()
    # Vertical post (x=13..18, y=20..26)
    for y in range(20, 27):
        for x in range(13, 19):
            fork_coords.add((x, y))
    # Left fork arm sweeping out-and-up to visible wooden prong tip at x=1..5, y=11..16
    left_arm_spans = {
        23: (10, 15),
        22: (8, 14),
        21: (6, 12),
        20: (5, 10),
        19: (4, 8),
        18: (3, 7),
        17: (2, 6),
        16: (2, 5),
        15: (1, 5),
        14: (1, 4),
        13: (1, 4),
        12: (2, 4),
    }
    for y, (x1, x2) in left_arm_spans.items():
        for x in range(x1, x2 + 1):
            fork_coords.add((x, y))
    # Right fork arm sweeping out-and-up to visible wooden prong tip at x=26..30, y=12..17
    right_arm_spans = {
        23: (16, 21),
        22: (17, 23),
        21: (19, 25),
        20: (21, 26),
        19: (23, 27),
        18: (24, 28),
        17: (25, 29),
        16: (26, 29),
        15: (26, 30),
        14: (27, 30),
        13: (27, 30),
        12: (27, 29),
    }
    for y, (x1, x2) in right_arm_spans.items():
        for x in range(x1, x2 + 1):
            fork_coords.add((x, y))

    fork_border = inner_border(fork_coords)
    for x, y in fork_coords:
        if (x, y) in fork_border:
            put(img, x, y, wood[0])
        else:
            # Bark shading: left prong & left trunk lit, crotch & right prong shaded
            if x < 10:
                col = wood[5] if (x + y) % 3 != 0 else wood[4]
            elif x <= 15:
                col = wood[4] if x == 14 else wood[3]
            elif x <= 18:
                col = wood[2] if x == 16 else wood[1]
            else:
                col = wood[3] if (x == 27 and y <= 16) else wood[2]
            if 20 <= y <= 22 and 13 <= x <= 18:
                col = wood[1]
            put(img, x, y, col)

    # Cut wood end-grain on top of the two protruding Y-fork tips
    put(img, 2, 13, wood[6])
    put(img, 3, 13, wood[5])
    put(img, 28, 13, wood[5])
    put(img, 29, 13, wood[4])

    # 4. Broad tilted sunflower seed head (x=4..27, y=2..21)
    # Slightly canted 1px lower on right so it sits naturally tilted in the wooden Y-fork
    head_coords = set()
    for y in range(2, 22):
        for x in range(4, 28):
            tilt_y = y - 0.04 * (x - 15.5)
            dx = (x - 15.5) / 11.8
            dy = (tilt_y - 11.8) / 9.4
            if dx * dx + dy * dy <= 1.0:
                head_coords.add((x, y))

    # Dried golden-amber withered winter petals curling from the lower/side rim
    petal_clusters = [
        # Left petals
        [(3, 15, 0), (4, 15, 4), (3, 16, 3), (4, 16, 3)],
        [(4, 18, 0), (5, 18, 4), (5, 19, 3), (4, 19, 0)],
        # Bottom-left & bottom curled petals
        [(7, 20, 4), (8, 20, 3), (7, 21, 3), (8, 21, 2), (7, 22, 0), (8, 22, 0), (6, 21, 0)],
        [(11, 21, 4), (12, 21, 3), (11, 22, 2), (12, 22, 0), (10, 21, 0)],
        [(15, 21, 3), (16, 21, 2), (15, 22, 2), (16, 22, 0), (14, 22, 0)],
        [(19, 21, 3), (20, 21, 2), (20, 22, 1), (21, 22, 0), (19, 22, 0)],
        # Bottom-right & right petals
        [(23, 20, 2), (24, 20, 1), (24, 21, 0), (23, 21, 0)],
        [(27, 16, 2), (28, 16, 0), (27, 17, 1), (28, 17, 0)],
    ]

    # Fibrous golden-tan seed-head saucer/bract cup (straw ramp)
    head_border = inner_border(head_coords)
    for x, y in head_coords:
        if (x, y) in head_border:
            put(img, x, y, straw[0])
        else:
            nx = (x - 15.5) / 11.8
            ny = (y - 11.8) / 9.4
            # Ribbed vertical bract shading around the thick tilted rim
            rib = 1 if (x % 3 == 0 and y >= 18) else 0
            if nx < -0.45:
                idx = 4 - rib
            elif nx < 0.15:
                idx = (3 if ny < 0.65 else 2) - rib
            elif nx < 0.60:
                idx = 2 - rib
            else:
                idx = 1
            idx = max(1, min(5, idx))
            put(img, x, y, straw[idx])

    # Stamp the dried amber sunflower ray-petals along the rim
    for cluster in petal_clusters:
        for px, py, c in cluster:
            put(img, px, py, yellow[c])

    # 5. Exposed dark oval seed center (packed dark striped seeds, x=7..24, y=8..18)
    oval_coords = set()
    for y in range(8, 20):
        for x in range(6, 26):
            tilt_y = y - 0.04 * (x - 15.5)
            dx = (x - 15.5) / 8.8
            dy = (tilt_y - 13.4) / 5.1
            if dx * dx + dy * dy <= 1.0 and (x, y) in head_coords:
                oval_coords.add((x, y))

    oval_border = inner_border(oval_coords)
    for x, y in oval_coords:
        nx = (x - 15.5) / 8.8
        ny = (y - 13.4) / 5.1
        if (x, y) in oval_border:
            put(img, x, y, seeds[0])
        else:
            # Diagonal Fibonacci-like packed seed grid with convex cushion shading
            checker = (x + y) % 2 == 0
            glint = (x * 3 + y * 5) % 7 == 0
            if glint and nx < 0.35 and ny < 0.55:
                col = seeds[4] if nx < -0.1 else seeds[3]
            elif checker:
                col = seeds[2] if (nx < 0.35 and ny < 0.55) else seeds[1]
            else:
                col = seeds[1] if nx < 0.45 else seeds[0]
            put(img, x, y, col)

    # 6. Thick lip of snow covering the top plane (y=2..7) and overhanging the dark oval center (y=7..10)
    lip_bottom = {
        4: 10, 5: 10, 6: 11, 7: 11, 8: 10, 9: 10, 10: 9,
        11: 9, 12: 9, 13: 10, 14: 10, 15: 9, 16: 9, 17: 9,
        18: 10, 19: 10, 20: 10, 21: 9, 22: 10, 23: 10, 24: 11,
        25: 11, 26: 10, 27: 10,
    }
    snow_coords = set()
    for x, y in head_coords:
        if y <= lip_bottom.get(x, 9):
            snow_coords.add((x, y))
    # Slight puffed snow crown height at top
    for x in range(10, 21):
        if (x, 3) in snow_coords:
            snow_coords.add((x, 2))

    snow_border = inner_border(snow_coords)
    for x, y in snow_coords:
        yb = lip_bottom.get(x, 9)
        dist_from_lip = yb - y
        nx = (x - 15.5) / 11.8
        is_top_or_side_outer = (
            (x - 1, y) not in snow_coords
            or (x + 1, y) not in snow_coords
            or (x, y - 1) not in snow_coords
        )
        if dist_from_lip == 0:
            # Bottom overhanging rim of the thick snow lip
            put(img, x, y, snow[0] if (x <= 5 or x >= 26) else (snow[1] if nx > 0.2 else snow[2]))
        elif is_top_or_side_outer:
            put(img, x, y, snow[0])
        elif dist_from_lip == 1:
            # Thick vertical front face of the snow lip
            put(img, x, y, snow[3] if nx < 0.15 else snow[2])
        elif dist_from_lip == 2:
            # Bright rounded upper bevel of the overhanging snow lip
            put(img, x, y, snow[5] if nx < 0.35 else snow[4])
        else:
            # Broad 3/4 top snow plane
            if nx < 0.15:
                col = snow[5]
            elif nx < 0.55:
                col = snow[4]
            else:
                col = snow[3]
            put(img, x, y, col)

    # Crisp cast shadow directly beneath the thick overhanging lip of snow onto the dark seed center
    for x in range(6, 26):
        sy = lip_bottom.get(x, 9) + 1
        if (x, sy) in oval_coords:
            put(img, x, sy, seeds[0])
        elif (x, sy) in head_coords and (x, sy) not in head_border:
            put(img, x, sy, straw[1])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-folded-earflap-cap", (32, 16), draw_folded_earflap_cap),
        ("fa-frosted-hydrangea-heads", (32, 32), draw_frosted_hydrangea_heads),
        ("fa-snowy-sunflower-feeder", (32, 32), draw_snowy_sunflower_feeder),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()