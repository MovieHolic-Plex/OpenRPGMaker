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


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_split_pear_flask() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sh0, sh1, sh2 = PAL["ink"][0], PAL["pavement"][0], PAL["pavement"][1]
    ck = PAL["cedar"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh6 = PAL["white"][6]
    am = PAL["orange"]
    yl = PAL["yellow"]
    bl = PAL["blue"]

    # 1. Soft opaque contact shadow under the cork foot
    draw.rectangle([11, 30, 21, 30], fill=sh2)
    draw.rectangle([13, 30, 19, 30], fill=sh1)
    draw.rectangle([8, 29, 24, 29], fill=sh2)
    draw.rectangle([10, 29, 22, 29], fill=sh1)
    draw.rectangle([12, 29, 20, 29], fill=sh0)
    draw.rectangle([7, 28, 25, 28], fill=sh1)
    draw.rectangle([9, 28, 23, 28], fill=sh0)

    # 2. Two separate glass necks above (clear V/keyhole gap at x=15..16)
    # Left neck (x=7..14, y=2..9)
    left_neck_rows = {
        2: [(8, gl[0]), (9, gl[4]), (10, gl[5]), (11, gl[5]), (12, gl[3]), (13, gl[0])],
        3: [(7, gl[0]), (8, wh6), (9, gl[1]), (10, gl[1]), (11, gl[1]), (12, gl[2]), (13, gl[4]), (14, gl[0])],
        4: [(7, gl[0]), (8, gl[6]), (9, wh6), (10, cw[4]), (11, cw[4]), (12, gl[5]), (13, gl[3]), (14, gl[0])],
        5: [(8, gl[0]), (9, gl[5]), (10, gl[4]), (11, gl[3]), (12, gl[2]), (13, gl[0])],
        6: [(9, gl[0]), (10, wh6), (11, gl[5]), (12, gl[3]), (13, gl[2]), (14, gl[0])],
        7: [(9, gl[0]), (10, gl[6]), (11, gl[4]), (12, gl[3]), (13, gl[2]), (14, gl[0])],
        8: [(8, gl[0]), (9, wh6), (10, gl[5]), (11, gl[4]), (12, gl[3]), (13, gl[2]), (14, gl[0])],
        9: [(8, gl[0]), (9, gl[6]), (10, gl[5]), (11, gl[4]), (12, gl[3]), (13, gl[2]), (14, gl[1]), (15, gl[0])],
    }
    for y, row in left_neck_rows.items():
        for x, col in row:
            px(img, x, y, col)

    # Right neck (x=16..24, y=2..9)
    right_neck_rows = {
        2: [(18, gl[0]), (19, gl[4]), (20, gl[4]), (21, gl[3]), (22, gl[2]), (23, gl[0])],
        3: [(17, gl[0]), (18, gl[6]), (19, gl[2]), (20, gl[1]), (21, gl[1]), (22, gl[1]), (23, gl[3]), (24, gl[0])],
        4: [(17, gl[0]), (18, gl[6]), (19, cw[4]), (20, gl[5]), (21, gl[5]), (22, gl[4]), (23, gl[2]), (24, gl[0])],
        5: [(18, gl[0]), (19, gl[4]), (20, gl[3]), (21, gl[2]), (22, gl[2]), (23, gl[0])],
        6: [(17, gl[0]), (18, gl[5]), (19, gl[4]), (20, gl[3]), (21, gl[2]), (22, gl[0])],
        7: [(17, gl[0]), (18, gl[5]), (19, gl[3]), (20, gl[2]), (21, gl[2]), (22, gl[0])],
        8: [(17, gl[0]), (18, gl[4]), (19, gl[3]), (20, gl[3]), (21, gl[2]), (22, gl[1]), (23, gl[0])],
        9: [(16, gl[0]), (17, gl[4]), (18, gl[3]), (19, gl[3]), (20, gl[2]), (21, gl[2]), (22, gl[1]), (23, gl[0])],
    }
    for y, row in right_neck_rows.items():
        for x, col in row:
            px(img, x, y, col)

    # 3. Pear body spans (y=10..24), nested flat-backed halves split along x=15 | x=16
    pear_spans = {
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (5, 26),
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (8, 23),
        24: (10, 21),
    }

    for y, (x0, x1) in pear_spans.items():
        for x in range(x0, x1 + 1):
            is_left = x <= 15
            # Clear glass upper shoulder above the liquid level (y=10..12)
            if y <= 11 or (y == 12 and (x <= 7 or x >= 24)):
                if x == x0 or x == x1 or x == 16:
                    col = gl[0]
                elif x == 15:
                    col = gl[1]
                elif is_left:
                    if x <= x0 + 2:
                        col = gl[6] if x == x0 + 1 else gl[5]
                    elif x == 14:
                        col = gl[4]
                    else:
                        col = gl[3]
                else:
                    if x == 17:
                        col = gl[5]
                    elif x >= x1 - 2:
                        col = gl[1] if x == x1 - 1 else gl[2]
                    else:
                        col = gl[3]
                px(img, x, y, col)
                continue

            # Straight double-wall central seam between amber (x<=15) and blue (x>=16)
            if x == 15:
                px(img, x, y, am[0])
                continue
            if x == 16:
                px(img, x, y, bl[0])
                continue

            # Outer silhouette outlines in each material's darkest ramp color
            if x == x0:
                px(img, x, y, am[0])
                continue
            if x == x1:
                px(img, x, y, bl[0])
                continue

            if is_left:
                # Amber chamber: 3/4 D-shaped top meniscus plane at y=12..15, rich volume below
                if y == 12:
                    col = am[5] if x <= 11 else am[4]
                elif y in (13, 14):
                    if x == x0 + 1:
                        col = am[5]
                    elif x == 14:
                        col = am[4]
                    elif x in (8, 9, 10) and y == 13:
                        col = yl[5]
                    else:
                        col = yl[4]
                elif y == 15:
                    # Front meniscus rim curving slightly up at edges
                    if x in (x0 + 1, 14):
                        col = am[4]
                    elif x <= 10:
                        col = yl[5]
                    else:
                        col = am[5]
                else:
                    # Front amber volume with top-left light and inner flat-wall depth
                    if x == 14:
                        col = am[2] if y < 21 else am[1]
                    else:
                        d_lit = math.hypot((x - 7.5) * 0.9, (y - 16.5) * 0.95)
                        if d_lit < 3.0:
                            col = am[4]
                        elif d_lit < 5.6:
                            col = am[3]
                        elif y < 22 and x < 12:
                            col = am[2]
                        else:
                            col = am[1]
                px(img, x, y, col)
            else:
                # Blue chamber: 3/4 D-shaped top meniscus plane at y=12..15, cobalt volume below
                if y == 12:
                    col = bl[5] if x <= 20 else bl[4]
                elif y in (13, 14):
                    if x == 17:
                        col = bl[5]
                    elif x == x1 - 1:
                        col = bl[3]
                    elif x in (18, 19, 20) and y == 13:
                        col = gl[6]
                    else:
                        col = bl[4]
                elif y == 15:
                    if x == x1 - 1:
                        col = bl[3]
                    elif x <= 21:
                        col = bl[5]
                    else:
                        col = bl[4]
                else:
                    if x == 17:
                        col = bl[4] if y <= 18 else (bl[3] if y <= 21 else bl[2])
                    else:
                        d_lit = math.hypot((x - 19.0) * 0.95, (y - 16.5) * 0.95)
                        if d_lit < 2.6:
                            col = bl[3]
                        elif d_lit < 5.8 and x <= 23 and y <= 21:
                            col = bl[2]
                        else:
                            col = bl[1]
                px(img, x, y, col)

    # Crisp glass specular highlights and subsurface rim reflections
    for x, y, c in [
        (8, 10, wh6), (7, 11, wh6), (7, 12, gl[6]),
        (6, 15, wh6), (5, 16, wh6), (5, 17, wh6), (5, 18, yl[5]), (5, 19, yl[5]), (6, 20, am[5]), (6, 21, am[4]),
        (18, 16, bl[4]), (18, 17, bl[4]),
        (25, 17, bl[3]), (25, 18, bl[3]), (25, 19, bl[3]), (24, 20, bl[3]), (24, 21, bl[2]),
    ]:
        px(img, x, y, c)

    # 4. Shared 3/4 cork foot cradling the nested pear base (y=22..28)
    # Side wraps at y=22..24
    for x, c in [(5, ck[0]), (6, ck[5]), (25, ck[2]), (26, ck[0])]:
        px(img, x, 22, c)
    for x, c in [(5, ck[0]), (6, ck[5]), (7, ck[4]), (8, ck[0]), (23, ck[0]), (24, ck[3]), (25, ck[2]), (26, ck[0])]:
        px(img, x, 23, c)
    for x, c in [
        (5, ck[0]), (6, ck[5]), (7, ck[6]), (8, ck[4]), (9, ck[3]), (10, ck[0]),
        (21, ck[0]), (22, ck[3]), (23, ck[2]), (24, ck[2]), (25, ck[1]), (26, ck[0]),
    ]:
        px(img, x, 24, c)

    # Front lip and rounded cork band at y=25..28
    px(img, 6, 25, ck[0])
    for x in range(7, 25):
        if x in (10, 11, 12, 13, 14):
            c = ck[6]
        elif x in (7, 8, 9, 15, 16, 17):
            c = ck[5]
        elif x in (18, 19, 20):
            c = ck[4]
        elif x in (21, 22):
            c = ck[3]
        else:
            c = ck[2]
        px(img, x, 25, c)
    px(img, 25, 25, ck[0])
    # Dark inner seating crease just above the front cork bevel
    hspan(img, 11, 15, 24, am[0])
    hspan(img, 16, 20, 24, bl[0])

    px(img, 6, 26, ck[0])
    for x in range(7, 25):
        if x <= 10:
            c = ck[4]
        elif x <= 17:
            c = ck[3]
        elif x <= 21:
            c = ck[2]
        else:
            c = ck[1]
        px(img, x, 26, c)
    px(img, 25, 26, ck[0])

    for x in range(7, 25):
        if x in (7, 8, 9, 22, 23, 24):
            c = ck[0]
        elif x <= 13:
            c = ck[3]
        elif x <= 18:
            c = ck[2]
        else:
            c = ck[1]
        px(img, x, 27, c)

    hspan(img, 10, 21, 28, ck[0])

    # Cork pore texture speckles
    for x, y, c in [
        (8, 25, ck[3]), (11, 26, ck[2]), (14, 26, ck[5]),
        (16, 27, ck[1]), (19, 26, ck[2]), (21, 26, ck[1]), (13, 27, ck[2]),
    ]:
        px(img, x, y, c)

    return img


def render_masked_part(
    canvas: Image.Image,
    mask: set[tuple[int, int]],
    outline_color: tuple[int, int, int, int],
    shade_fn,
) -> None:
    for x, y in mask:
        is_border = (
            x == 0
            or x == canvas.width - 1
            or y == 0
            or y == canvas.height - 1
            or (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_border:
            px(canvas, x, y, outline_color)
        else:
            px(canvas, x, y, shade_fn(x, y))


def draw_violet_knob(
    canvas: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
) -> None:
    v_out = PAL["ink"][0]       # #1a1226 darkest violet outline
    v_dark = PAL["ink"][1]      # #2b203f deep violet shadow
    v_mid = PAL["ink"][2]       # #3d2f52 rich mid violet
    v_plum = PAL["rooftile"][1] # #562945 warm amethyst body
    v_glow = PAL["pink"][2]     # #984c6a internal amethyst refraction
    v_lav0 = PAL["white"][0]    # #6e6a84 soft violet
    v_peri = PAL["navy"][5]     # #8690c4 bright periwinkle-violet top plane
    v_lav2 = PAL["white"][2]    # #b4b0be lit lilac top bevel
    v_lav3 = PAL["white"][3]    # #d0ccd4 bright gleam edge
    v_spec = PAL["white"][6]    # #fcfaf4 crisp glass specular highlight

    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    mask: set[tuple[int, int]] = set()
    for y in range(canvas.height):
        for x in range(canvas.width):
            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            # Squircle-like broad glass cushion disc (superellipse power ~2.3)
            dist = (abs(u) ** 2.3 + abs(v) ** 2.3) ** (1.0 / 2.3)
            if dist <= 1.0:
                mask.add((x, y))

    def shade_knob(x: int, y: int) -> tuple[int, int, int, int]:
        dx = x - cx
        dy = y - cy
        u = (dx * ca + dy * sa) / rx
        v = (-dx * sa + dy * ca) / ry

        # 3/4 elliptical top table/dome occupies upper ~58% of the knob
        top_v = v + 0.18
        top_dist = math.hypot(u * 1.08, top_v * 1.65)

        # Specular highlight toward top-left in world space
        wx = dx / rx
        wy = dy / ry
        if math.hypot(wx + 0.36, wy + 0.38) < 0.27:
            return v_spec
        if math.hypot(wx + 0.28, wy + 0.32) < 0.42:
            return v_lav3

        if top_dist <= 0.78:
            # Visible 3/4 top plane of the broad violet knob
            if wx + wy < -0.15:
                return v_lav2
            if wx < 0.22:
                return v_peri
            return v_lav0

        if 0.78 < top_dist <= 0.96 and v < 0.22:
            # Front bevel ridge separating top plane from thick side rim
            return v_lav2 if wx < 0.0 else v_lav0

        # Thick translucent violet glass side wall below the top bevel
        if math.hypot(u + 0.18, v - 0.36) < 0.34:
            return v_glow
        if wx < -0.15:
            return v_plum
        if wx < 0.30 and wy < 0.45:
            return v_mid
        return v_dark

    render_masked_part(canvas, mask, v_out, shade_knob)


def draw_frosted_stem_in_straw(canvas: Image.Image, x0: int, y0: int, x1: int, y1: int) -> None:
    cw = PAL["coolwhite"]
    mask = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}

    def shade_stem(x: int, y: int) -> tuple[int, int, int, int]:
        t = (x - x0) / max(1, (x1 - x0))
        if t < 0.35:
            return cw[4]
        if t < 0.70:
            return cw[3]
        return cw[1]

    render_masked_part(canvas, mask, cw[0], shade_stem)


def draw_glass_stopper_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(42)

    sh0, sh1, sh2 = PAL["ink"][0], PAL["pavement"][0], PAL["pavement"][1]
    st = PAL["straw"]
    cw = PAL["coolwhite"]
    wh6 = PAL["white"][6]

    # 1. Soft opaque contact shadow under the shallow basket
    for y in range(26, 31):
        for x in range(5, 29):
            d = math.hypot((x - 16.5) / 11.2, (y - 28.2) / 2.2)
            if d <= 0.62:
                px(img, x, y, sh0)
            elif d <= 0.84:
                px(img, x, y, sh1)
            elif d <= 1.0:
                px(img, x, y, sh2)

    # 2. Shallow straw basket back rim & 3/4 elliptical interior straw bed (y=13..22)
    back_mask: set[tuple[int, int]] = set()
    for y in range(13, 24):
        for x in range(2, 30):
            d = math.hypot((x - 15.5) / 13.6, (y - 18.0) / 4.6)
            if d <= 1.0:
                back_mask.add((x, y))

    def shade_basket_interior(x: int, y: int) -> tuple[int, int, int, int]:
        d = math.hypot((x - 15.5) / 13.6, (y - 18.0) / 4.6)
        # Braided back rim ring
        if d > 0.80 and y <= 18:
            twist = (x + y) % 3
            if twist == 0:
                return st[1]
            return st[4] if x < 16 else st[3]
        # Criss-cross straw bedding inside shallow tray
        stalk = ((x * 3 + y * 5) % 7)
        if d > 0.66:
            return st[2] if stalk < 4 else st[1]
        if stalk == 0:
            return st[4]
        if stalk in (1, 2):
            return st[3]
        if stalk in (3, 4):
            return st[2]
        return st[1]

    render_masked_part(img, back_mask, st[0], shade_basket_interior)

    # 3. Back-Center Stopper (Stopper 2) & Back-Left Stopper (Stopper 1) jutting above rim
    draw_frosted_stem_in_straw(img, 15, 9, 19, 16)
    draw_violet_knob(img, cx=17.0, cy=5.8, rx=5.3, ry=3.9, angle_deg=4.0)

    draw_frosted_stem_in_straw(img, 6, 12, 10, 18)
    draw_violet_knob(img, cx=8.0, cy=8.5, rx=5.3, ry=4.0, angle_deg=-10.0)

    # Loose straw wisps overlapping the tucked stopper stems inside the basket
    for x, y, c in [
        (6, 17, st[3]), (7, 17, st[4]), (8, 18, st[3]), (9, 17, st[2]), (10, 18, st[4]),
        (14, 15, st[3]), (15, 16, st[4]), (16, 16, st[3]), (17, 15, st[2]), (18, 16, st[3]),
        (12, 17, st[4]), (13, 18, st[3]), (20, 16, st[2]),
    ]:
        px(img, x, y, c)

    # 4. Shallow woven front wall & low front lip (dipped slightly at x=12..18 where plug rests)
    front_mask: set[tuple[int, int]] = set()
    lip_y_for_x: dict[int, int] = {}
    for x in range(2, 30):
        u = (x - 15.5) / 13.6
        if abs(u) > 1.0:
            continue
        # Front half of rim ellipse with a gentle 1px low dip across the front center
        rim_y = 18.0 + 3.1 * math.sqrt(max(0.0, 1.0 - u * u))
        if 11 <= x <= 19:
            rim_y += 0.75 * math.cos(((x - 15.0) / 4.5) * (math.pi / 2.0))
        top_y = int(round(rim_y))
        lip_y_for_x[x] = top_y

        # Shallow rounded basket bottom curve
        bot_y = int(round(19.2 + 8.8 * math.sqrt(max(0.0, 1.0 - (u * 0.98) ** 2))))
        for y in range(top_y, min(28, bot_y) + 1):
            front_mask.add((x, y))

    def shade_basket_front(x: int, y: int) -> tuple[int, int, int, int]:
        ly = lip_y_for_x.get(x, 21)
        # Braided front lip right below the top rim outline
        if y == ly + 1:
            if (x % 3) == 0:
                return st[2] if x < 18 else st[1]
            if x < 12:
                return st[5]
            if x < 21:
                return st[4]
            return st[3]

        # Staggered horizontal wicker weave blocks across the shallow front wall
        row_band = (y - 21) // 2
        brick_phase = (x + row_band * 2) % 4
        is_seam = (brick_phase == 0) or ((y - 21) % 2 == 1 and brick_phase == 2)

        # Directional lighting from top-left across curved front wall
        light = 1.0 - ((x - 3) / 26.0) * 0.65 - ((y - 20) / 9.0) * 0.35
        if rng.random() < 0.05:
            light -= 0.08

        if is_seam:
            if light > 0.62:
                return st[2]
            return st[1]
        else:
            if light > 0.74:
                return st[5]
            if light > 0.54:
                return st[4]
            if light > 0.34:
                return st[3]
            return st[2]

    render_masked_part(img, front_mask, st[0], shade_basket_front)

    # 5. Stopper 3: tapered frosted ground-glass plug resting across the low front lip + broad violet knob
    ax, ay = 18.8, 16.2
    bx, by = 10.4, 24.6
    vx, vy = bx - ax, by - ay
    seg_len = math.hypot(vx, vy)
    ux, uy = vx / seg_len, vy / seg_len
    # Perpendicular normal pointing up-left toward the top-left light source
    nx, ny = uy, -ux  # (-0.707, -0.707)

    plug_mask: set[tuple[int, int]] = set()
    plug_coords: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(14, 28):
        for x in range(8, 24):
            dx, dy = x - ax, y - ay
            t = (dx * ux + dy * uy) / seg_len
            s = dx * nx + dy * ny
            if -0.02 <= t <= 1.0:
                if t < 0.22:
                    # Pinched glass collar right below Knob 3
                    rad = 1.85
                else:
                    # Conical tapered ground-glass plug (wide at shoulder, narrow at blunt tip)
                    u_taper = (t - 0.22) / 0.78
                    rad = 2.85 * (1.0 - u_taper) + 1.45 * u_taper
                if abs(s) <= rad:
                    plug_mask.add((x, y))
                    plug_coords[(x, y)] = (t, s, rad)

    # Cast contact shadow from the overhanging tapered plug onto the front straw wall
    for px_x, px_y in plug_mask:
        for sx, sy, col in [(px_x + 1, px_y + 1, st[0]), (px_x + 2, px_y + 1, st[1])]:
            if (sx, sy) in front_mask and (sx, sy) not in plug_mask:
                cur = img.getpixel((sx, sy))
                if cur != st[0]:
                    px(img, sx, sy, col)

    def shade_tapered_plug(x: int, y: int) -> tuple[int, int, int, int]:
        t, s, rad = plug_coords[(x, y)]
        sn = s / max(0.5, rad)  # negative = upper-left lit ridge, positive = lower-right shade
        if t < 0.22:
            # Violet-tinted glass collar transition
            if sn < -0.2:
                return PAL["white"][2]
            if sn < 0.35:
                return PAL["white"][0]
            return PAL["ink"][2]
        if t > 0.89:
            # Flat ground-glass blunt end facet
            return cw[3] if sn < 0.0 else cw[2]
        if sn < -0.35:
            return wh6 if t < 0.72 else cw[5]
        if sn < 0.12:
            return cw[4]
        if sn < 0.52:
            return cw[3] if t < 0.65 else cw[2]
        return cw[1]

    render_masked_part(img, plug_mask, cw[0], shade_tapered_plug)

    # Broad violet knob of Stopper 3 above the right basket rim, tilted toward its tapered plug
    draw_violet_knob(img, cx=23.6, cy=12.2, rx=5.4, ry=4.1, angle_deg=-38.0)

    return img


def draw_hibiscus_dye_brick() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    cmap = {
        ".": None,
        # Contact shadow
        "s": PAL["ink"][0],       # #1a1226
        "z": PAL["pavement"][0],  # #2a2640
        # Pressed burgundy hibiscus petal exterior
        "0": PAL["maple"][0],     # #2c1024 darkest burgundy outline
        "1": PAL["maple"][1],     # #4c1428 dark burgundy shadow / petal crease
        "r": PAL["red"][0],       # #3a1030 deep wine crevice
        "v": PAL["rooftile"][1],  # #562945 plum petal tone
        "2": PAL["red"][1],       # #641a30 mid-dark burgundy
        "3": PAL["maple"][2],     # #701c2c rich mid burgundy
        "4": PAL["red"][2],       # #8e2a30 lit burgundy petal ridge
        "5": PAL["maple"][3],     # #942c30 bright top-left petal scallop
        # Chipped front-right corner exposing bright pink core
        "p": PAL["pink"][0],      # #3c1c38 dark pink outline on exposed chip edge
        "q": PAL["pink"][1],      # #6a3050 berry fracture rim
        "a": PAL["pink"][2],      # #984c6a shaded pink core
        "b": PAL["pink"][3],      # #c47088 bright pink core body
        "c": PAL["pink"][4],      # #e09aa8 vivid bright pink core
        "d": PAL["pink"][5],      # #f4c8cc bright pink core highlight
    }

    rows = [
        "................",
        "................",
        "..000.0000.000..",
        ".05540554304320.",
        ".054215431432v0.",
        ".03554235431120.",
        ".043214531dccbp.",
        ".04534531ddcbp..",
        ".0212312qcdcbp..",
        ".0321v211ccbp...",
        ".02121r1qbcap...",
        ".0121r11qbaps...",
        ".01r1101raps.cp.",
        "..00000000sz.ps.",
        "..zsssssszz.....",
        "................",
    ]

    for y, row in enumerate(rows):
        if len(row) != 16:
            raise ValueError(f"Row {y} length {len(row)} != 16")
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                px(img, x, y, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-pear-flask", (32, 32), draw_split_pear_flask()),
        ("fa-glass-stopper-basket", (32, 32), draw_glass_stopper_basket()),
        ("fa-hibiscus-dye-brick", (16, 16), draw_hibiscus_dye_brick()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        verify_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()