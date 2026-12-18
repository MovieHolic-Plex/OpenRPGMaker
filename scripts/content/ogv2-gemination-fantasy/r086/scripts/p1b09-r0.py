import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int],
) -> None:
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hazelnut(
    img: Image.Image,
    cx: int,
    cy: int,
    wide: bool = False,
    cap_side: int = 0,
    bright: bool = True,
) -> None:
    """Draw a single plump golden hazelnut (3x3 or 4x3) with dark crevice and pale basal cap."""
    dark = PAL["floorwood"][0]
    shd = PAL["orange"][2]
    mid = PAL["orange"][3]
    warm = PAL["yellow"][3]
    hi = PAL["yellow"][4] if bright else PAL["orange"][4]
    spec = PAL["yellow"][5]
    cap_d = PAL["cream"][3]
    cap_l = PAL["cream"][4]

    if not wide:
        # 3x3 rounded nut body + soft dark tuck outline
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                if (dx in (-1, 2)) and (dy in (-1, 2)):
                    continue
                put(img, cx + dx, cy + dy, dark)
        put(img, cx, cy, hi)
        put(img, cx + 1, cy, warm)
        put(img, cx, cy + 1, mid)
        put(img, cx + 1, cy + 1, shd)
        if bright:
            put(img, cx, cy, spec)
        if cap_side == 1:
            put(img, cx + 1, cy, cap_l)
        elif cap_side == 2:
            put(img, cx, cy + 1, cap_d)
    else:
        # 4x3 plump nut
        for dy in range(-1, 3):
            for dx in range(-1, 4):
                if (dx in (-1, 3)) and (dy in (-1, 2)):
                    continue
                put(img, cx + dx, cy + dy, dark)
        put(img, cx, cy, spec if bright else hi)
        put(img, cx + 1, cy, hi)
        put(img, cx + 2, cy, mid)
        put(img, cx, cy + 1, warm)
        put(img, cx + 1, cy + 1, mid)
        put(img, cx + 2, cy + 1, shd)
        if cap_side == 1:
            put(img, cx + 2, cy, cap_l)
            put(img, cx + 2, cy + 1, cap_d)
        elif cap_side == 2:
            put(img, cx, cy, cap_l)
            put(img, cx + 1, cy, hi)


def make_hazel_nut_bin() -> Image.Image:
    """32x32: Upright short hollow log full of golden hazelnuts, deep front rim scoop, wide pale wood strip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(4201)

    # 1. Soft opaque contact shadow on floor (shifted slightly bottom-right from top-left light)
    fill_ellipse(img, 16.4, 26.8, 12.2, 3.8, PAL["pavement"][0])
    fill_ellipse(img, 16.0, 26.5, 11.2, 3.2, PAL["asphalt"][0])
    fill_ellipse(img, 15.6, 26.2, 9.8, 2.5, PAL["ink"][0])

    # 2. Top opening & back rim of the hollow log (cx=15.5, cy=8.6, rx=11.6, ry=5.3)
    cx, cy_top = 15.5, 8.6
    rx_out, ry_out = 11.6, 5.3
    for y in range(2, 16):
        for x in range(4, 28):
            dx = (x - cx) / rx_out
            dy = (y - cy_top) / ry_out
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.83:
                    # Outer bark rim outline
                    col = PAL["wood"][0] if x < 16 else PAL["darkwood"][0]
                elif d2 >= 0.56:
                    # Pale cut sapwood ring along the log's top rim
                    if x < 12 and y < 9:
                        col = PAL["cream"][5]
                    elif x < 19:
                        col = PAL["cream"][4]
                    else:
                        col = PAL["cream"][3]
                    # Subtle growth ring detail
                    if 0.67 <= d2 <= 0.72 and (x + y) % 2 == 0:
                        col = PAL["cedar"][4]
                else:
                    # Deep hollow interior wall before nuts
                    if x < 13:
                        col = PAL["darkwood"][1]
                    elif x < 20:
                        col = PAL["darkwood"][2]
                    else:
                        col = PAL["wood"][2]
                put(img, x, y, col)

    # Inner dark bark/sapwood lip separating wood ring from hollow cavity
    for x in range(6, 26):
        arc_in = math.sqrt(max(0.0, 1.0 - ((x - cx) / 9.0) ** 2))
        yb_in = int(round(cy_top - 3.7 * arc_in))
        put(img, x, yb_in, PAL["wood"][2] if x < 15 else PAL["wood"][1])

    # 3. Plump golden hazelnuts heaped in the hollow and spilling into the front scoop (x=8..18, y down to 19)
    nuts = [
        # Back row
        (8, 6, False, 0, False),
        (11, 5, True, 1, True),
        (15, 5, True, 0, True),
        (19, 6, False, 1, True),
        (22, 7, False, 0, False),
        # Upper-mid mound
        (7, 8, True, 2, True),
        (10, 7, True, 0, True),
        (14, 7, True, 1, True),
        (18, 7, True, 0, True),
        (21, 8, True, 1, False),
        # Center heap
        (6, 10, False, 0, True),
        (9, 9, True, 1, True),
        (13, 9, True, 2, True),
        (16, 9, True, 1, True),
        (20, 10, True, 0, True),
        (23, 10, False, 1, False),
        # Lower hollow & upper scoop transition
        (8, 11, True, 0, True),
        (11, 11, True, 1, True),
        (15, 11, True, 0, True),
        (18, 11, False, 2, True),
        (21, 11, False, 0, False),
        # Deep front scoop mound (x=9..18, y=13..18)
        (9, 13, True, 1, True),
        (13, 13, True, 2, True),
        (16, 13, False, 1, True),
        (10, 15, True, 0, True),
        (14, 15, True, 1, True),
        (11, 17, True, 2, True),
        (14, 17, False, 1, False),
    ]
    for ncx, ncy, wide, cap_side, bright in nuts:
        draw_hazelnut(img, ncx, ncy, wide=wide, cap_side=cap_side, bright=bright)

    # 4. Front cylindrical log wall with deep U-scoop (x=8..18) & wide pale exposed wood strip (x=19..25)
    for x in range(4, 28):
        nx = (x - cx) / 11.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_front_base = int(round(8.8 + 5.1 * arc))
        y_bot = int(round(24.5 + 4.3 * arc))

        # Deep scoop cut from front rim centered at x=13.0 (spans x=8..18, drops 6 px to y=20)
        scoop_drop = 0
        if 8 <= x <= 18:
            sx = (x - 13.0) / 5.4
            if abs(sx) < 1.0:
                scoop_drop = int(round(6.2 * math.sqrt(max(0.0, 1.0 - sx * sx))))
        y_rim = y_front_base + scoop_drop

        for y in range(y_rim, y_bot + 1):
            # Organic ragged bark border around the wide pale exposed wood strip on the right-front side
            pale_left = 19 - (1 if y in (14, 15, 21, 22, 23) else 0)
            pale_right = 25 - (1 if y in (13, 26, 27) else 0)
            in_pale_strip = pale_left <= x <= pale_right

            # Outer silhouette outlines matched to material ramp
            if x == 4:
                put(img, x, y, PAL["wood"][0])
                continue
            if x == 27:
                put(img, x, y, PAL["darkwood"][0])
                continue
            if y == y_bot:
                put(img, x, y, PAL["cedar"][0] if in_pale_strip else PAL["darkwood"][0])
                continue

            # Top carved wood bevel along front rim and U-scoop (2px thick cut sapwood lip)
            dy_rim = y - y_rim
            if dy_rim == 0:
                if 8 <= x <= 18:
                    put(img, x, y, PAL["cedar"][1] if x <= 12 else PAL["cedar"][2])
                elif in_pale_strip:
                    put(img, x, y, PAL["cream"][5])
                else:
                    put(img, x, y, PAL["wood"][1])
                continue
            if dy_rim == 1 and (8 <= x <= 18 or in_pale_strip):
                # Scoop bevel normal: right slope (x=14..18) faces top-left light -> brightest pale wood
                if x >= 14:
                    put(img, x, y, PAL["cream"][5])
                elif x >= 11:
                    put(img, x, y, PAL["cream"][4])
                else:
                    put(img, x, y, PAL["cedar"][4])
                continue
            if dy_rim == 2 and 9 <= x <= 17:
                put(img, x, y, PAL["cream"][4] if x >= 13 else PAL["cedar"][3])
                continue
            if dy_rim == 3 and 9 <= x <= 17:
                # Bark border directly beneath carved scoop lip
                put(img, x, y, PAL["wood"][1])
                continue

            # Wide strip of pale debarked wood down one side (x ~ 19..25, full height)
            if in_pale_strip:
                if x == pale_left:
                    # Crisp cast shadow from thick torn bark edge onto exposed sapwood
                    col = PAL["cedar"][2] if y % 3 != 0 else PAL["cream"][1]
                elif x == pale_left + 1:
                    col = PAL["cream"][5] if y < 22 else PAL["cream"][4]
                elif x <= 22:
                    col = PAL["cream"][4]
                elif x <= 24:
                    col = PAL["cream"][3]
                else:
                    col = PAL["cream"][2]

                # Subtle vertical pale wood grain & small sapwood knot
                if (x == 21 and 14 <= y <= 24 and y % 2 == 0):
                    col = PAL["cream"][5]
                elif (x == 23 and 15 <= y <= 25 and y % 3 == 1):
                    col = PAL["straw"][3]
                if x == 22 and y == 19:
                    col = PAL["cedar"][3]
                elif x == 22 and y == 20:
                    col = PAL["cream"][2]

                put(img, x, y, col)
                continue

            # Craggy vertical bark plates everywhere else (left side x=5..18, far right edge x=26)
            if x >= 25:
                # Far-right bark wrapping around cylinder shadow side
                col = PAL["darkwood"][1] if (y + x) % 3 == 0 else PAL["darkwood"][2]
            elif x <= 7:
                # Brightly lit left cylinder bark
                fissure = (x == 6 and y % 5 in (1, 2))
                if fissure:
                    col = PAL["wood"][2]
                elif x == 5 and y < 21:
                    col = PAL["wood"][5]
                else:
                    col = PAL["wood"][4] if (y % 4 != 0) else PAL["cha"][5]
            elif x <= 11:
                fissure = (x == 9 and y % 4 != 0) or (x == 11 and y % 5 in (0, 1))
                if fissure:
                    col = PAL["wood"][1] if y > 22 else PAL["wood"][2]
                else:
                    col = PAL["wood"][4] if y < 20 else PAL["wood"][3]
                    if x == 8 and y in (15, 16, 20):
                        col = PAL["wood"][5]
            else:
                # Mid-front bark below the U-scoop
                fissure = (x in (13, 16) and (y + rng.randint(0, 1)) % 3 != 0)
                if fissure:
                    col = PAL["wood"][1]
                else:
                    col = PAL["wood"][3] if x < 16 else PAL["wood"][2]

            put(img, x, y, col)

    # Small rustic moss flecks near damp base on left bark
    put(img, 6, 24, PAL["moss"][3])
    put(img, 7, 25, PAL["moss"][4])
    put(img, 6, 25, PAL["moss"][2])
    put(img, 8, 26, PAL["moss"][2])

    return img


def draw_thick_segment(
    img: Image.Image,
    x0: float,
    y0: int,
    x1: float,
    y1: int,
    half_w: float,
    cols: list[tuple[int, int, int, int]],
) -> None:
    """Draw a sturdy tapered wooden leg/strut shaded left-to-right with material outline cols[0]."""
    ylo, yhi = min(y0, y1), max(y0, y1)
    span = max(1, yhi - ylo)
    for y in range(ylo, yhi + 1):
        t = (y - y0) / (y1 - y0) if y1 != y0 else 0.0
        cx = x0 + (x1 - x0) * t
        hw = half_w * (1.0 - 0.14 * ((y - ylo) / span))
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        w = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == yhi:
                put(img, x, y, cols[0])
            else:
                frac = (x - xl) / w
                if frac < 0.42:
                    put(img, x, y, cols[3])
                elif frac < 0.72:
                    put(img, x, y, cols[2])
                else:
                    put(img, x, y, cols[1])


def make_fishing_net_chair() -> Image.Image:
    """32x48: Broad oval landing-net hoop chair back with coarse mesh, solid pine seat, splayed front legs."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft grounded opaque contact shadow under the splayed chair base
    fill_ellipse(img, 16.0, 42.8, 12.8, 3.2, PAL["pavement"][0])
    fill_ellipse(img, 15.8, 42.6, 11.0, 2.5, PAL["asphalt"][0])
    fill_ellipse(img, 5.0, 44.5, 3.2, 1.5, PAL["ink"][0])
    fill_ellipse(img, 26.8, 44.5, 3.2, 1.5, PAL["ink"][0])
    fill_ellipse(img, 8.2, 41.2, 2.5, 1.3, PAL["ink"][0])
    fill_ellipse(img, 23.2, 41.2, 2.5, 1.3, PAL["ink"][0])

    # 2. Shorter recessed rear pine legs & side stretcher bars (drawn behind front plane)
    rear_left_cols = [PAL["wood"][0], PAL["wood"][1], PAL["cedar"][1], PAL["cedar"][2]]
    rear_right_cols = [PAL["darkwood"][0], PAL["darkwood"][2], PAL["wood"][1], PAL["cedar"][1]]
    draw_thick_segment(img, 9.2, 34, 8.0, 41, 1.4, rear_left_cols)
    draw_thick_segment(img, 22.2, 34, 23.4, 41, 1.4, rear_right_cols)

    # Side stretchers connecting front and back legs
    for y_st, x_l, x_r in ((38, 7, 9), (39, 6, 8)):
        for x in range(x_l, x_r + 1):
            put(img, x, y_st, PAL["cedar"][2] if y_st == 38 else PAL["cedar"][0])
    for y_st, x_l, x_r in ((38, 22, 24), (39, 23, 25)):
        for x in range(x_l, x_r + 1):
            put(img, x, y_st, PAL["cedar"][1] if y_st == 38 else PAL["wood"][0])

    # 3. Coarse mesh inside the broad oval landing-net hoop (transparent alpha=0 diamond holes!)
    hcx, hcy = 15.5, 13.0
    rx_in, ry_in = 8.9, 8.4
    for y in range(4, 23):
        for x in range(6, 26):
            dx = (x - hcx) / rx_in
            dy = (y - hcy) / ry_in
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Slight parabolic 3D bag sag so the mesh curves like a real landing net pocket
                y_bag = y - int(round(0.04 * (x - hcx) ** 2))
                d1 = (x + y_bag) % 4 == 0
                d2 = (x - y_bag + 40) % 4 == 0
                if d1 or d2:
                    if r2 > 0.78:
                        # Perimeter mesh shadow near hoop frame
                        col = PAL["soil"][1] if x > 16 else PAL["straw"][1]
                    elif d1 and d2:
                        # Bright knotted twine intersections
                        col = PAL["cream"][5] if (x + y < 29) else PAL["straw"][4]
                    else:
                        if x + y < 26:
                            col = PAL["cream"][3]
                        elif x + y < 33:
                            col = PAL["straw"][3]
                        else:
                            col = PAL["straw"][2]
                    put(img, x, y, col)

    # 4. Broad oval bent-pine landing-net hoop & back support braces
    # Side braces mortising hoop flanks into back corners of pine seat
    brace_l = [PAL["cedar"][0], PAL["cedar"][2], PAL["cedar"][3], PAL["cedar"][4]]
    brace_r = [PAL["cedar"][0], PAL["cedar"][1], PAL["cedar"][2], PAL["cedar"][3]]
    draw_thick_segment(img, 7.6, 20, 8.6, 25, 1.4, brace_l)
    draw_thick_segment(img, 23.4, 20, 22.4, 25, 1.4, brace_r)

    # 3D back-thickness rim of bent-pine hoop (offset +1 right/+1 down for 3/4 thickness)
    rx_out, ry_out = 11.6, 10.9
    for y in range(2, 26):
        for x in range(4, 29):
            dx_b = (x - (hcx + 0.8)) / rx_out
            dy_b = (y - (hcy + 0.6)) / ry_out
            d2_b = dx_b * dx_b + dy_b * dy_b
            dx_ib = (x - (hcx + 0.8)) / 8.7
            dy_ib = (y - (hcy + 0.6)) / 8.2
            d2_ib = dx_ib * dx_ib + dy_ib * dy_ib
            if d2_b <= 1.0 and d2_ib >= 1.0:
                put(img, x, y, PAL["wood"][0] if d2_b > 0.84 or d2_ib < 1.18 else PAL["cedar"][1])

    # Main front bent-pine landing-net hoop
    lash_angles = [-2.5, -1.9, -1.2, -0.5, 0.2, 0.9, 2.2]
    for y in range(2, 25):
        for x in range(4, 28):
            dx = (x - hcx) / rx_out
            dy = (y - hcy) / ry_out
            d2_out = dx * dx + dy * dy
            dx_i = (x - hcx) / 8.7
            dy_i = (y - (hcy + 0.2)) / 8.2
            d2_in = dx_i * dx_i + dy_i * dy_i

            if d2_out <= 1.0 and d2_in >= 1.0:
                ang = math.atan2(dy, dx)
                is_lash = any(abs(ang - la) < 0.11 for la in lash_angles)
                if d2_out >= 0.85:
                    col = PAL["cedar"][0] if (x + y < 30) else PAL["wood"][0]
                elif d2_in <= 1.18:
                    col = PAL["cedar"][0]
                elif is_lash:
                    # Twine whipping tying the net onto the wooden hoop
                    col = PAL["cream"][4] if (x + y < 28) else PAL["straw"][2]
                else:
                    # Smooth bent-pine hoop shading from top-left light to bottom-right shadow
                    light = -0.72 * dx - 0.69 * dy
                    if light > 0.45:
                        col = PAL["cedar"][6] if d2_out < 0.72 else PAL["cedar"][5]
                    elif light > 0.05:
                        col = PAL["cedar"][5]
                    elif light > -0.35:
                        col = PAL["cedar"][4]
                    else:
                        col = PAL["cedar"][2] if d2_out > 0.74 else PAL["cedar"][3]
                put(img, x, y, col)

    # Landing-net wooden Y-throat block / handle tenon joining hoop bottom into seat back
    for y in range(21, 26):
        half = 3 if y <= 23 else 2
        xl = int(round(hcx - half))
        xr = int(round(hcx + half))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(img, x, y, PAL["cedar"][0])
            elif x < hcx:
                put(img, x, y, PAL["cedar"][5] if y < 24 else PAL["cedar"][4])
            else:
                put(img, x, y, PAL["cedar"][3] if y < 24 else PAL["cedar"][2])
    put(img, 15, 23, PAL["wood"][1])
    put(img, 16, 23, PAL["cedar"][2])

    # 5. Solid sculpted pine seat (9px visible 3/4 top plane y=24..32 + 3px front slab face y=33..35)
    for y in range(24, 33):
        t = (y - 24) / 8.0
        xl = int(round(6.0 - 2.0 * t))
        xr = int(round(25.0 + 2.0 * t))
        if y in (24, 32):
            xl += 1
            xr -= 1
        for x in range(xl, xr + 1):
            if y == 24:
                # Back outline & contact under hoop
                if 13 <= x <= 18 or x in (8, 9, 22, 23):
                    put(img, x, y, PAL["cedar"][0])
                else:
                    put(img, x, y, PAL["cedar"][0])
            elif x == xl:
                put(img, x, y, PAL["cedar"][0])
            elif x == xr:
                put(img, x, y, PAL["wood"][0])
            elif y == 32:
                # Front top beveled arris highlight of solid pine slab
                if x < 16:
                    put(img, x, y, PAL["cedar"][6])
                elif x < 23:
                    put(img, x, y, PAL["cedar"][5])
                else:
                    put(img, x, y, PAL["cedar"][4])
            else:
                # Top surface of solid pine seat with subtle sculpted saddle dish & wood grain
                dish = ((x - 15.5) / 8.0) ** 2 + ((y - 28.5) / 3.2) ** 2
                if y == 25 and (7 <= x <= 10 or 12 <= x <= 19 or 21 <= x <= 24):
                    col = PAL["cedar"][2]  # Cast shadow right in front of hoop mounts
                elif x <= xl + 2:
                    col = PAL["cedar"][6] if y >= 27 else PAL["cedar"][5]
                elif dish < 0.72:
                    # Subtle carved seat hollow
                    col = PAL["cedar"][3] if x > 14 else PAL["cedar"][4]
                    if y == 29 and 11 <= x <= 15:
                        col = PAL["cedar"][5]
                else:
                    col = PAL["cedar"][5] if x < 18 else PAL["cedar"][4]

                # Fine horizontal pine plank grain
                if y in (27, 30) and (x + y) % 5 == 0 and x < xr - 1:
                    col = PAL["cedar"][3]
                put(img, x, y, col)

    # Visible dark wood tenon pegs on seat top back corners
    for px, py in ((8, 26), (23, 26)):
        put(img, px, py, PAL["wood"][1])
        put(img, px + (1 if px < 16 else -1), py, PAL["cedar"][2])

    # Thick front face of solid pine seat slab (y=33..35)
    for y in range(33, 36):
        xl, xr = (5, 26) if y == 35 else (4, 27)
        for x in range(xl, xr + 1):
            if y == 35 or x == xl or x == xr:
                put(img, x, y, PAL["cedar"][0] if x < 20 else PAL["wood"][0])
            elif y == 33:
                if x < 12:
                    put(img, x, y, PAL["cedar"][4])
                elif x < 21:
                    put(img, x, y, PAL["cedar"][3])
                else:
                    put(img, x, y, PAL["cedar"][2])
            else:
                # End-grain ring texture along slab thickness
                if x % 4 == 0:
                    put(img, x, y, PAL["cedar"][1])
                else:
                    put(img, x, y, PAL["cedar"][3] if x < 11 else PAL["cedar"][2])

    # 6. Front cross-stretcher rung (y=39..40) & bold splayed front pine legs (y=35..45)
    for x in range(6, 26):
        put(img, x, 39, PAL["cedar"][4] if x < 16 else PAL["cedar"][3])
        put(img, x, 40, PAL["cedar"][0] if x > 17 else PAL["cedar"][1])

    front_left_cols = [PAL["cedar"][0], PAL["cedar"][2], PAL["cedar"][4], PAL["cedar"][5]]
    front_right_cols = [PAL["wood"][0], PAL["cedar"][1], PAL["cedar"][3], PAL["cedar"][4]]
    draw_thick_segment(img, 7.6, 35, 4.4, 45, 1.75, front_left_cols)
    draw_thick_segment(img, 23.4, 35, 26.6, 45, 1.75, front_right_cols)

    # Extra crisp top-left gleam on left splayed leg
    for y in range(36, 42):
        lx = int(round(7.6 + (4.4 - 7.6) * ((y - 35) / 10.0) - 0.5))
        put(img, lx, y, PAL["cedar"][6] if y < 39 else PAL["cedar"][5])

    return img


def draw_red_roll_spiral(img: Image.Image, x0: int, y0: int) -> None:
    """Draw a 10x10 front-facing spiral end for the single red blanket roll."""
    # Exact 10x10 8-connected spiral template:
    # '#' = outer dark red outline, 'S' = inner spiral groove,
    # 'H' = bright top-left fold highlight, 'L' = lit red, 'M' = mid red, 'D' = shaded red
    grid = [
        "...####...",
        "..#HHLL#..",
        ".#HSSSLM#.",
        "#HSHHLSMD#",
        "#HSHSLMS##",
        "#LSMLMSMD#",
        "#LMSSMDSS#",
        ".#MDDDSD#.",
        "..#DDDD#..",
        "...####...",
    ]
    # Refine row 4 & 6 right border so outer circle stays symmetric 4-6-8-10-10-10-10-8-6-4
    grid[4] = "#HSHSLMSD#"
    grid[6] = "#LMSSMDSD#"
    grid[7] = ".#MDDDSD#."
    grid[8] = "..#DDDS#.."

    cmap = {
        "#": PAL["red"][0],
        "H": PAL["red"][5],
        "L": PAL["red"][4],
        "M": PAL["red"][3],
        "D": PAL["red"][2],
    }
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "S":
                col = PAL["red"][1] if (dx + dy < 7) else PAL["red"][0]
            else:
                col = cmap[ch]
            put(img, x0 + dx, y0 + dy, col)
    # Specular wool highlight on top-left coil
    put(img, x0 + 3, y0 + 1, PAL["aka"][6])


def draw_checked_roll_spiral(img: Image.Image, x0: int, y0: int, ramp_name: str) -> None:
    """Draw a 9x9 front-facing spiral end for a checked blanket roll (alternating cream & colored checks)."""
    # Exact 9x9 8-connected 2-turn spiral template:
    # '#' = outline, 'S' = spiral seam, 'A' = cream check block, 'B' = colored check block
    grid = [
        "..#####..",
        ".#AABBA#.",
        ".#BSSSA#.",
        "#BSAABSB#",
        "#ASBSASB#",
        "#ASBBSAA#",
        ".#BSSAB#.",
        ".#BAABB#.",
        "..#####..",
    ]
    ramp = PAL[ramp_name]
    cream = PAL["cream"]

    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            light_zone = dx + dy  # 0 (top-left) .. 16 (bottom-right)
            if ch == "#":
                col = ramp[0]
            elif ch == "S":
                col = ramp[1] if light_zone < 7 else ramp[0]
            elif ch == "A":
                if light_zone <= 5:
                    col = cream[6]
                elif light_zone <= 8:
                    col = cream[5]
                elif light_zone <= 11:
                    col = cream[4]
                else:
                    col = cream[3]
            else:  # 'B' colored check
                if light_zone <= 5:
                    col = ramp[4]
                elif light_zone <= 9:
                    col = ramp[3]
                else:
                    col = ramp[2]
            put(img, x0 + dx, y0 + dy, col)


def make_checkered_bedroll_shelf() -> Image.Image:
    """32x48: Freestanding triangular pine shelf holding two checked blanket rolls below a single red roll."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Grounded opaque contact shadow beneath A-frame feet and bottom shelf
    fill_ellipse(img, 16.0, 44.2, 13.6, 2.2, PAL["pavement"][0])
    fill_ellipse(img, 15.8, 44.0, 11.8, 1.6, PAL["asphalt"][0])
    for x in range(2, 7):
        put(img, x, 45, PAL["ink"][0])
    for x in range(26, 31):
        put(img, x, 45, PAL["ink"][0])

    # Geometry helpers for the 3/4 top-down triangular A-frame shelf
    # Front gable apex cap is at y=11 (x=10..21), base feet reach y=44 (x=1..30); depth offset = 9 px up (-Y)
    depth = 9

    def x_outer_left(yf: float) -> int:
        return int(round(10.0 - (yf - 11.0) * 9.0 / 33.0))

    def x_outer_right(yf: float) -> int:
        return 31 - x_outer_left(yf)

    # 2. 3/4 Top-down pine top cap (y=2..11, x=10..21) & sloping outer pine side boards
    # Top horizontal apex cap plank
    for y in range(2, 12):
        for x in range(10, 22):
            if y == 2 or x in (10, 21):
                put(img, x, y, PAL["cedar"][0])
            elif y == 6:
                put(img, x, y, PAL["cedar"][3])  # Front-to-back plank seam
            elif y == 10:
                put(img, x, y, PAL["cedar"][6] if x < 17 else PAL["cedar"][5])
            else:
                col = PAL["cedar"][5] if (x < 18) else PAL["cedar"][4]
                if y == 4 and x in (12, 13, 14):
                    col = PAL["cedar"][6]
                put(img, x, y, col)

    # Left sloping outer side plane (x=1..9, faces top-left directly toward light)
    for x in range(1, 10):
        yf = int(round(11.0 + (10 - x) * 33.0 / 9.0))
        yb = yf - depth
        for y in range(yb, yf + 1):
            if y == yb or x == 1:
                put(img, x, y, PAL["cedar"][0])
            elif y == yb + 1:
                put(img, x, y, PAL["cedar"][6] if y < 22 else PAL["cedar"][5])
            elif y == yb + 4:
                put(img, x, y, PAL["cedar"][3])  # Sloping plank join seam
            else:
                put(img, x, y, PAL["cedar"][5] if y < 28 else PAL["cedar"][4])

    # Right sloping outer side plane (x=22..30, faces top-right away from light -> shaded pine)
    for x in range(22, 31):
        yf = int(round(11.0 + (x - 21) * 33.0 / 9.0))
        yb = yf - depth
        for y in range(yb, yf + 1):
            if y == yb or x == 30:
                put(img, x, y, PAL["wood"][0])
            elif y == yb + 4:
                put(img, x, y, PAL["cedar"][1])  # Sloping plank join seam
            else:
                put(img, x, y, PAL["cedar"][3] if y < 22 else PAL["cedar"][2])

    # 3. Recessed dark cubby interiors & visible recessed horizontal shelf top planes
    for y in range(13, 40):
        xl_in = x_outer_left(y) + 3
        xr_in = x_outer_right(y) - 3
        for x in range(xl_in, xr_in + 1):
            if y in (23, 24):
                # Visible 3/4 top surface of middle shelf inside cubby corners
                put(img, x, y, PAL["cedar"][3] if x < 16 else PAL["cedar"][2])
            elif y in (38, 39):
                # Visible 3/4 top surface of bottom shelf inside cubby corners
                put(img, x, y, PAL["cedar"][3] if x < 16 else PAL["cedar"][2])
            else:
                # Deep shadowed interior behind rolls
                col = PAL["darkwood"][1] if (xl_in + 1 < x < xr_in - 1) else PAL["wood"][1]
                put(img, x, y, col)

    # 4. Upper single red blanket roll: receding 3D cylinder top (y=13..16) + 10x10 front spiral end (x=11..20, y=15..24)
    for y in range(13, 18):
        half = 3 if y == 13 else 4
        xl = int(math.floor(15.5 - half)) + 1
        xr = int(math.ceil(15.5 + half)) - 1
        for x in range(xl, xr + 1):
            if y == 13 or x == xl or x == xr:
                put(img, x, y, PAL["red"][0])
            elif y == 14 and 13 <= x <= 18:
                # Leather cinch strap across cylinder top
                put(img, x, y, PAL["floorwood"][4] if x < 16 else PAL["floorwood"][2])
            else:
                if x <= 14:
                    put(img, x, y, PAL["red"][5] if y == 14 else PAL["red"][4])
                elif x <= 17:
                    put(img, x, y, PAL["red"][3])
                else:
                    put(img, x, y, PAL["red"][2])

    draw_red_roll_spiral(img, 11, 15)

    # 5. Lower two checked blanket rolls: receding 3D checkered cylinder tops (y=27..32) + 9x9 front spiral ends
    # Left roll: forest-green & cream check (x=7..15, y=31..39)
    for y in range(27, 33):
        xl, xr = (9, 14) if y == 27 else (8, 15)
        for x in range(xl, xr + 1):
            if y == 27 or x == xl or x == xr:
                put(img, x, y, PAL["foliage"][0])
            else:
                chk = ((x - 8) // 2 + (y - 28) // 2) % 2
                if chk == 0:
                    col = PAL["cream"][5] if x <= 11 else PAL["cream"][4]
                else:
                    col = PAL["foliage"][4] if x <= 11 else PAL["foliage"][3]
                put(img, x, y, col)

    # Right roll: navy-blue & cream check (x=16..24, y=31..39)
    for y in range(27, 33):
        xl, xr = (17, 22) if y == 27 else (16, 23)
        for x in range(xl, xr + 1):
            if y == 27 or x == xl or x == xr:
                put(img, x, y, PAL["blue"][0])
            else:
                chk = ((x - 16) // 2 + (y - 28) // 2) % 2
                if chk == 0:
                    col = PAL["cream"][5] if x <= 19 else PAL["cream"][3]
                else:
                    col = PAL["blue"][4] if x <= 19 else PAL["blue"][2]
                put(img, x, y, col)

    draw_checked_roll_spiral(img, 7, 31, "foliage")
    draw_checked_roll_spiral(img, 16, 31, "blue")

    # 6. Front gable frame: thick sloping pine sides (3px thick), top cap edge, middle & bottom shelves, feet
    # Top front horizontal cap thickness (y=11..12, x=10..21)
    for x in range(10, 22):
        put(img, x, 11, PAL["cedar"][6] if x < 17 else PAL["cedar"][4])
        put(img, x, 12, PAL["cedar"][0] if 12 <= x <= 19 else PAL["cedar"][3])

    # Middle pine divider shelf front face (y=25..26)
    ml, mr = x_outer_left(25) + 2, x_outer_right(25) - 2
    for x in range(ml, mr + 1):
        put(img, x, 25, PAL["cedar"][5] if x < 16 else PAL["cedar"][4])
        put(img, x, 26, PAL["cedar"][0])

    # Bottom sturdy pine shelf front face (y=40..42)
    bl, br = x_outer_left(41) + 2, x_outer_right(41) - 2
    for x in range(bl, br + 1):
        put(img, x, 40, PAL["cedar"][5] if x < 16 else PAL["cedar"][4])
        put(img, x, 41, PAL["cedar"][3] if x < 17 else PAL["cedar"][2])
        put(img, x, 42, PAL["cedar"][0] if x < 20 else PAL["wood"][0])

    # Thick sloping front pine side planks (3px wide each, extending to y=44 as splayed A-frame feet)
    for y in range(11, 45):
        xl = x_outer_left(y)
        xr = x_outer_right(y)

        # Left thick sloping front plank: columns xl, xl+1, xl+2
        put(img, xl, y, PAL["cedar"][0])
        if y == 44:
            put(img, xl + 1, y, PAL["cedar"][0])
            put(img, xl + 2, y, PAL["cedar"][0])
            put(img, xl + 3, y, PAL["cedar"][0])
        else:
            put(img, xl + 1, y, PAL["cedar"][5] if y < 30 else PAL["cedar"][4])
            # Inner border vs wooden shelf joinery
            if y in (25, 40, 41):
                put(img, xl + 2, y, PAL["cedar"][4])
            else:
                put(img, xl + 2, y, PAL["cedar"][0] if y > 12 else PAL["cedar"][4])

        # Right thick sloping front plank: columns xr-2, xr-1, xr
        put(img, xr, y, PAL["wood"][0])
        if y == 44:
            put(img, xr - 1, y, PAL["wood"][0])
            put(img, xr - 2, y, PAL["wood"][0])
            put(img, xr - 3, y, PAL["wood"][0])
        else:
            put(img, xr - 1, y, PAL["cedar"][3] if y < 28 else PAL["cedar"][2])
            if y in (25, 40, 41):
                put(img, xr - 2, y, PAL["cedar"][3])
            else:
                put(img, xr - 2, y, PAL["cedar"][0] if y > 12 else PAL["cedar"][3])

    # Foot inner verticals (y=43) & wooden dowel pegs at shelf mortise joints
    put(img, x_outer_left(43) + 3, 43, PAL["cedar"][0])
    put(img, x_outer_right(43) - 3, 43, PAL["wood"][0])
    for py in (25, 41):
        put(img, x_outer_left(py) + 1, py, PAL["wood"][1])
        put(img, x_outer_right(py) - 1, py, PAL["wood"][1])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-hazel-nut-bin", (32, 32), make_hazel_nut_bin()),
        ("fa-lodge-fishing-net-chair", (32, 48), make_fishing_net_chair()),
        ("fa-lodge-checkered-bedroll-shelf", (32, 48), make_checkered_bedroll_shelf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()