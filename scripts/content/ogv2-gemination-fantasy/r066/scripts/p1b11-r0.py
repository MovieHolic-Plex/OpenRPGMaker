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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [(*hex_to_rgb(c), 255) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def draw_ellipse_shadow(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, inner_col, outer_col
) -> None:
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.72:
                put(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put(img, x, y, outer_col)


def draw_thick_leg(
    img: Image.Image,
    x0: float,
    y0: int,
    x1: float,
    y1: int,
    width: int,
    ramp: str,
    recessed: bool = False,
) -> None:
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        xc = int(round(x0 + (x1 - x0) * t))
        left = xc - width // 2
        right = left + width - 1
        for x in range(left, right + 1):
            if y == y0 or y == y1 or x == left or x == right:
                put(img, x, y, C(ramp, 0))
            else:
                rel = x - left
                if recessed:
                    shade = 2 if rel == 1 else 1
                else:
                    if rel == 1:
                        shade = 5 if y < y0 + (y1 - y0) // 2 else 4
                    elif rel == 2 and width >= 5:
                        shade = 3
                    else:
                        shade = 2
                put(img, x, y, C(ramp, shade))


def build_huntsmans_sketch_stool() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under stool and three feet
    draw_ellipse_shadow(img, 14.0, 27.0, 11.2, 3.0, C("asphalt", 0), C("asphalt", 1))
    draw_ellipse_shadow(img, 5.5, 28.5, 3.2, 1.5, C("asphalt", 0), C("asphalt", 1))
    draw_ellipse_shadow(img, 22.5, 28.8, 3.2, 1.5, C("asphalt", 0), C("asphalt", 1))
    draw_ellipse_shadow(img, 13.5, 24.8, 2.8, 1.3, C("asphalt", 0), C("asphalt", 1))

    # 2. Recessed third (back-center) leg & wooden cross-stretcher rungs
    draw_thick_leg(img, 13.5, 17, 13.5, 25, 4, "wood", recessed=True)

    # T-stretcher connecting legs at y=22..23
    hline(img, 7, 20, 22, C("wood", 0))
    hline(img, 7, 19, 23, C("wood", 3))
    hline(img, 14, 20, 23, C("wood", 2))
    hline(img, 7, 20, 24, C("wood", 0))

    # Front-left and front-right splayed stool legs
    draw_thick_leg(img, 8.5, 17, 5.0, 28, 4, "wood", recessed=False)
    draw_thick_leg(img, 18.5, 18, 22.5, 29, 4, "wood", recessed=False)

    # 3. Stool wooden seat base / apron (3/4 oval)
    scx, scy_wood = 12.5, 16.3
    srx, sry = 9.6, 4.7
    for y in range(9, 23):
        for x in range(2, 24):
            d = math.hypot((x - scx) / srx, (y - scy_wood) / sry)
            if d <= 1.0:
                if d >= 0.87:
                    put(img, x, y, C("wood", 0))
                else:
                    nx = (x - scx) / srx
                    if nx < -0.35:
                        put(img, x, y, C("wood", 4))
                    elif nx < 0.2:
                        put(img, x, y, C("wood", 3))
                    else:
                        put(img, x, y, C("wood", 1))

    # 4. Green upholstered/painted stool top seat (3/4 top plane; left crescent stays exposed)
    scy_top = 14.5
    grx, gry = 9.4, 4.5
    seat_mask = set()
    for y in range(8, 21):
        for x in range(2, 24):
            d = math.hypot((x - scx) / grx, (y - scy_top) / gry)
            if d <= 1.0:
                seat_mask.add((x, y))

    for (x, y) in seat_mask:
        is_border = any(
            (x + dx, y + dy) not in seat_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, C("green", 0))
        else:
            nx = (x - scx) / grx
            ny = (y - scy_top) / gry
            light = -0.65 * nx - 0.75 * ny
            if light > 0.42:
                col = C("green", 5)
            elif light > 0.12:
                col = C("green", 4)
            elif light > -0.25:
                col = C("green", 3)
            elif light > -0.55:
                col = C("green", 2)
            else:
                col = C("green", 1)
            if (x + y * 2) % 7 == 0 and light > -0.2 and light < 0.38:
                col = C("green", 4)
            put(img, x, y, col)

    # Brass upholstery tack accents along the visible left seat apron
    for tx, ty in ((5, 17), (8, 19), (11, 20)):
        put(img, tx, ty, C("yellow", 3))

    # Cast shadow of the tilted sketch board onto the green seat
    for y in range(10, 20):
        bx_left = 15.0 - 4.0 * ((y - 3.0) / 14.0)
        for sx in (int(round(bx_left)) - 2, int(round(bx_left)) - 1):
            if (sx, y) in seat_mask:
                cur = img.getpixel((sx, y))
                if cur != C("green", 0):
                    put(img, sx, y, C("green", 1))

    # Small wooden prop strut behind the right side of the tilted sketch board
    draw.polygon([(21, 17), (23, 17), (28, 11), (26, 11)], fill=C("wood", 2), outline=C("wood", 0))

    # 5. Tilted Sketch Board on the right side of the stool
    # Parallelogram top plane: TL=(15, 3), TR=(29, 6), BR=(25, 20), BL=(11, 17)
    def board_uv(px: float, py: float) -> tuple[float, float]:
        dx = px - 15.0
        dy = py - 3.0
        u = (14.0 * dx + 4.0 * dy) / 208.0
        v = (-3.0 * dx + 14.0 * dy) / 208.0
        return u, v

    # Extruded bottom/right wooden thickness of the board (2px thick edge + bottom pencil ledge)
    thick_mask = set()
    for y in range(2, 24):
        for x in range(9, 31):
            u_b, v_b = board_uv(x - 0.5, y - 1.8)
            if -0.02 <= u_b <= 1.04 and -0.02 <= v_b <= 1.05:
                thick_mask.add((x, y))

    for (x, y) in thick_mask:
        is_border = any(
            (x + dx, y + dy) not in thick_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, C("cedar", 0))
        else:
            u_b, _ = board_uv(x - 0.5, y - 1.8)
            put(img, x, y, C("cedar", 2) if u_b < 0.7 else C("cedar", 1))

    # Top face of the tilted wooden sketch board
    top_mask = set()
    for y in range(2, 23):
        for x in range(10, 31):
            u, v = board_uv(x, y)
            if -0.02 <= u <= 1.02 and -0.02 <= v <= 1.02:
                top_mask.add((x, y))

    for (x, y) in top_mask:
        u, v = board_uv(x, y)
        is_border = any(
            (x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            if v > 0.92 or u > 0.92:
                put(img, x, y, C("cedar", 1))
            else:
                put(img, x, y, C("cedar", 0))
        else:
            if u < 0.10 or v < 0.09:
                col = C("cedar", 6) if (u + v) < 0.7 else C("cedar", 5)
            elif (u + v) < 0.95:
                col = C("cedar", 4)
            else:
                col = C("cedar", 3)
            # Subtle board grain
            if int(round(v * 14)) % 4 == 0 and col == C("cedar", 4):
                col = C("cedar", 3)
            put(img, x, y, col)

    # Raised wooden pencil ledge along bottom edge of sketch board + dark charcoal stick
    for x in range(11, 26):
        ly = int(round(17.0 + (x - 11) * (3.0 / 14.0)))
        put(img, x, ly, C("cedar", 5) if x < 20 else C("cedar", 4))
        put(img, x, ly + 1, C("cedar", 2))
        put(img, x, ly + 2, C("cedar", 0))
    # Charcoal drawing stick resting on ledge
    for x in range(14, 20):
        ly = int(round(17.0 + (x - 11) * (3.0 / 14.0)))
        put(img, x, ly, C("steel", 2) if x < 18 else C("steel", 4))

    # 6. Cream Sheet of Paper clipped to the sketch board
    paper_mask = set()
    for (x, y) in top_mask:
        u, v = board_uv(x, y)
        if 0.14 <= u <= 0.86 and 0.13 <= v <= 0.85:
            # Slight lifted bottom-right corner cutout
            if u > 0.80 and v > 0.79:
                continue
            paper_mask.add((x, y))

    # 1px paper drop-shadow onto right & bottom of wooden board
    for (x, y) in paper_mask:
        if (x + 1, y + 1) in top_mask and (x + 1, y + 1) not in paper_mask:
            if img.getpixel((x + 1, y + 1)) != C("cedar", 0):
                put(img, x + 1, y + 1, C("cedar", 2))

    for (x, y) in paper_mask:
        u, v = board_uv(x, y)
        right_edge = (x + 1, y) not in paper_mask
        bot_edge = (x, y + 1) not in paper_mask
        left_edge = (x - 1, y) not in paper_mask
        top_edge = (x, y - 1) not in paper_mask

        if right_edge or bot_edge:
            if u > 0.72 and v > 0.70:
                put(img, x, y, C("cream", 6))  # Curled corner highlight
            else:
                put(img, x, y, C("cream", 1))
        elif left_edge or top_edge:
            put(img, x, y, C("cream", 3))
        else:
            s = u + v
            if s < 0.78:
                put(img, x, y, C("cream", 6))
            elif s < 1.25:
                put(img, x, y, C("cream", 5))
            else:
                put(img, x, y, C("cream", 4))

    # Subtle huntsman's charcoal pine & ridge sketch on the cream paper
    sketch_pts_dark = [(19, 9), (19, 10), (18, 11), (20, 11), (19, 12), (17, 13), (21, 13), (19, 14)]
    sketch_pts_soft = [(22, 11), (23, 12), (16, 12), (20, 10), (18, 13)]
    for sx, sy in sketch_pts_soft:
        if (sx, sy) in paper_mask:
            put(img, sx, sy, C("cream", 2))
    for sx, sy in sketch_pts_dark:
        if (sx, sy) in paper_mask:
            put(img, sx, sy, C("cream", 1))

    # 7. Steel Spring Clip clamping the top of the cream sheet to the board
    clip_outline = [
        (20, 3), (21, 2), (22, 2), (23, 3),
        (24, 4), (24, 6), (23, 7), (20, 6), (19, 5), (19, 4),
    ]
    for cx_p, cy_p in clip_outline:
        put(img, cx_p, cy_p, C("steel", 0))
    # Clip body & bright metallic highlight
    put(img, 21, 3, C("steel", 6))
    put(img, 22, 3, C("steel", 5))
    put(img, 20, 4, C("steel", 5))
    put(img, 21, 4, C("steel", 4))
    put(img, 22, 4, C("steel", 3))
    put(img, 23, 4, C("steel", 2))
    put(img, 20, 5, C("steel", 4))
    put(img, 21, 5, C("steel", 6))
    put(img, 22, 5, C("steel", 4))
    put(img, 23, 5, C("steel", 2))
    put(img, 21, 6, C("steel", 0))
    put(img, 22, 6, C("steel", 0))
    # Clip cast shadow on paper
    if (21, 7) in paper_mask:
        put(img, 21, 7, C("cream", 2))
    if (22, 7) in paper_mask:
        put(img, 22, 7, C("cream", 2))

    return img


def draw_leather_coil(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    w, h = img.size
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if r <= 1.02:
                light = -0.65 * nx - 0.75 * ny
                if r >= 0.85:
                    # Dark leather outline of coil
                    put(img, x, y, C("cha", 1) if light < 0.45 else C("cha", 2))
                elif r < 0.25:
                    # Hollow center eye of coil
                    put(img, x, y, C("darkwood", 0))
                elif 0.52 <= r < 0.63:
                    # Spiral seam separating the broad flat leather wraps
                    put(img, x, y, C("cha", 2) if light < 0.2 else C("cha", 3))
                else:
                    # Broad tan rawhide/leather wraps
                    if light > 0.36:
                        col = C("cream", 5)
                    elif light > 0.08:
                        col = C("cha", 7)
                    elif light > -0.25:
                        col = C("cha", 6)
                    elif light > -0.55:
                        col = C("cha", 5)
                    else:
                        col = C("cha", 4)
                    put(img, x, y, col)


def build_snowshoe_stringing_basket() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow under shallow oval basket and floor leather strip
    draw_ellipse_shadow(img, 15.0, 12.6, 12.2, 2.5, C("asphalt", 0), C("asphalt", 1))
    for sx in range(19, 30):
        put(img, sx, 15, C("asphalt", 0) if sx < 28 else C("asphalt", 1))
    put(img, 18, 14, C("asphalt", 0))

    # 2. Shallow oval basket back rim & dark interior floor
    bcx, bcy = 15.0, 6.2
    orx, ory = 12.3, 4.6
    irx, iry = 10.7, 3.5

    for y in range(1, 12):
        for x in range(2, 29):
            do = math.hypot((x - bcx) / orx, (y - bcy) / ory)
            di = math.hypot((x - bcx) / irx, (y - bcy) / iry)
            if di < 1.0:
                put(img, x, y, C("darkwood", 0) if y < 6 else C("darkwood", 1))
            elif do <= 1.0:
                if do >= 0.88:
                    put(img, x, y, C("darkwood", 0))
                else:
                    # Braided wooden upper rim
                    braid = (x + y) % 2
                    if x < 12:
                        col = C("wood", 5) if braid == 0 else C("wood", 4)
                    elif x < 20:
                        col = C("wood", 4) if braid == 0 else C("wood", 3)
                    else:
                        col = C("wood", 3) if braid == 0 else C("wood", 2)
                    put(img, x, y, col)

    # 3. Three broad coils of tan leather lacing filling the basket
    draw_leather_coil(img, 8.2, 6.2, 3.9, 2.7)
    draw_leather_coil(img, 21.8, 6.2, 3.9, 2.7)
    draw_leather_coil(img, 15.0, 5.9, 4.2, 2.9)

    # 4. Shallow woven front wall and low braided front lip overlapping bottom of coils
    for x in range(3, 28):
        dx_n = (x - 15.0) / 12.2
        if abs(dx_n) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
            y_lip = int(round(6.1 + 3.6 * arc))
            y_bot = int(round(8.9 + 4.3 * arc))

            for y in range(y_lip, y_bot + 1):
                if abs(dx_n) >= 0.90 or y == y_bot:
                    put(img, x, y, C("darkwood", 0))
                elif y == y_lip:
                    # Low braided front lip
                    braid = x % 2
                    if x < 13:
                        col = C("wood", 5) if braid == 0 else C("wood", 4)
                    elif x < 20:
                        col = C("wood", 4) if braid == 0 else C("wood", 3)
                    else:
                        col = C("wood", 3) if braid == 0 else C("wood", 2)
                    put(img, x, y, col)
                else:
                    # Woven ash-splint front wall texture
                    checker = ((x // 2) + y) % 2
                    if y == y_lip + 1 and checker == 1:
                        # Under-rim shadow groove
                        col = C("darkwood", 2) if x >= 18 else C("wood", 1)
                    elif x < 12:
                        col = C("wood", 4) if checker == 0 else C("wood", 2)
                    elif x < 19:
                        col = C("wood", 3) if checker == 0 else C("wood", 1)
                    else:
                        col = C("wood", 2) if checker == 0 else C("darkwood", 2)
                    put(img, x, y, col)

    # 5. One flat tan leather strip looping over the low front lip and onto the floor
    # Emerging from between center & right coils
    put(img, 16, 8, C("cha", 2))
    put(img, 17, 8, C("cha", 6))
    put(img, 18, 8, C("cha", 5))
    put(img, 19, 8, C("cha", 1))

    # Cresting up and over the front basket lip (y=9..10)
    put(img, 16, 9, C("cha", 1))
    put(img, 17, 9, C("cream", 5))
    put(img, 18, 9, C("cha", 7))
    put(img, 19, 9, C("cha", 6))
    put(img, 20, 9, C("cha", 1))

    put(img, 17, 10, C("cha", 1))
    put(img, 18, 10, C("cha", 7))
    put(img, 19, 10, C("cha", 6))
    put(img, 20, 10, C("cha", 1))
    put(img, 21, 10, C("darkwood", 0))  # Cast shadow on rim

    # Dropping down the low front wall (y=11..12)
    put(img, 17, 11, C("cha", 1))
    put(img, 18, 11, C("cha", 6))
    put(img, 19, 11, C("cha", 5))
    put(img, 20, 11, C("cha", 1))
    put(img, 21, 11, C("darkwood", 0))  # Cast shadow on basket front

    put(img, 18, 12, C("cha", 1))
    put(img, 19, 12, C("cha", 6))
    put(img, 20, 12, C("cha", 5))
    put(img, 21, 12, C("cha", 4))

    # Sweeping flat across the floor & curling slightly at tip (x=19..29, y=11..15)
    for x in range(22, 26):
        put(img, x, 12, C("cha", 1))
    for x in range(26, 29):
        put(img, x, 11, C("cha", 1))

    floor_top = {
        19: C("cha", 6),
        20: C("cha", 7),
        21: C("cha", 7),
        22: C("cha", 6),
        23: C("cha", 6),
        24: C("cha", 5),
        25: C("cha", 5),
    }
    for x, col in floor_top.items():
        put(img, x, 13, col)

    floor_bot = {
        20: C("cha", 5),
        21: C("cha", 6),
        22: C("cha", 6),
        23: C("cha", 5),
        24: C("cha", 4),
        25: C("cha", 4),
    }
    for x, col in floor_bot.items():
        put(img, x, 14, col)

    # Slight upward curl at the cut leather tip on the right
    put(img, 26, 12, C("cha", 6))
    put(img, 27, 12, C("cha", 7))
    put(img, 28, 12, C("cream", 5))
    put(img, 29, 12, C("cha", 1))

    put(img, 26, 13, C("cha", 5))
    put(img, 27, 13, C("cha", 5))
    put(img, 28, 13, C("cha", 4))
    put(img, 29, 13, C("cha", 1))

    # Bottom dark leather edge along floor
    put(img, 19, 14, C("cha", 1))
    for x in range(20, 26):
        put(img, x, 15, C("cha", 1))
    for x in range(26, 29):
        put(img, x, 14, C("cha", 1))

    return img


def horn_bezier(t: float) -> tuple[float, float]:
    p0 = (13.0, 15.5)
    p1 = (24.0, 21.6)
    p2 = (43.5, 21.4)
    p3 = (40.5, 5.5)
    u = 1.0 - t
    x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
    y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
    return x, y


def horn_tangent(t: float) -> tuple[float, float]:
    dt = 0.002
    x0, y0 = horn_bezier(max(0.0, t - dt))
    x1, y1 = horn_bezier(min(1.0, t + dt))
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    return dx / ln, dy / ln


def horn_radius(t: float) -> float:
    flare = 1.9 * (max(0.0, 1.0 - t / 0.24) ** 2)
    return 1.35 + 5.45 * ((1.0 - t) ** 1.35) + flare


def draw_split_log(
    img: Image.Image,
    x_in: int,
    y_in: int,
    x_out: int,
    y_out: int,
    bark_on_top: bool,
) -> None:
    # Draw split log body from inside flared mouth (x_in, y_in) to front-left (x_out, y_out)
    steps = max(1, abs(x_in - x_out))
    for i in range(steps + 1):
        t = i / steps
        xc = int(round(x_in + (x_out - x_in) * t))
        yc = int(round(y_in + (y_out - y_in) * t))

        if bark_on_top:
            put(img, xc, yc - 2, C("darkwood", 0))
            put(img, xc, yc - 1, C("soil", 2) if (xc + yc) % 3 == 0 else C("darkwood", 3))
            put(img, xc, yc, C("cream", 4) if xc % 4 != 0 else C("cedar", 4))
            put(img, xc, yc + 1, C("cedar", 5) if xc % 3 != 0 else C("cedar", 3))
            put(img, xc, yc + 2, C("wood", 0))
        else:
            # Bright split heartwood flat plane on top, dark rough bark below
            put(img, xc, yc - 2, C("cedar", 1))
            put(img, xc, yc - 1, C("cream", 5) if (xc % 4 != 0) else C("cedar", 5))
            put(img, xc, yc, C("cedar", 6) if (xc % 3 != 0) else C("cedar", 4))
            put(img, xc, yc + 1, C("darkwood", 2) if (xc % 2 == 0) else C("darkwood", 1))
            put(img, xc, yc + 2, C("darkwood", 0))

    # Wedge / D-shaped cut split end-grain face at (x_out, y_out)
    ex, ey = x_out, y_out
    for dy in range(-2, 3):
        for dx in range(-1, 2):
            px, py = ex + dx, ey + dy
            if dx == -1 or abs(dy) == 2:
                put(img, px, py, C("wood", 0) if dy <= 0 else C("darkwood", 0))
            elif dx == 0 and dy == -1:
                put(img, px, py, C("cream", 6))
            elif dx == 0 and dy == 0:
                put(img, px, py, C("cedar", 4))  # Growth pith / split crack
            elif dy <= 0:
                put(img, px, py, C("cream", 5))
            else:
                put(img, px, py, C("cream", 3))


def draw_horn_foot(img: Image.Image, cx: int, y_top: int, y_bot: int) -> None:
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, y_bot - y_top)
        # Splayed lodge paw/bracket foot widens slightly at base
        half_w = 2 if t < 0.65 else 3
        x_shift = -1 if t > 0.5 else 0
        left = cx - half_w + x_shift
        right = cx + half_w + x_shift
        for x in range(left, right + 1):
            if y == y_top or y == y_bot or x == left or x == right:
                put(img, x, y, C("wood", 0))
            else:
                rel = x - left
                if rel == 1:
                    col = C("wood", 5) if y <= y_top + 2 else C("wood", 4)
                elif rel == 2:
                    col = C("wood", 3)
                else:
                    col = C("wood", 2) if rel == 3 else C("wood", 1)
                put(img, x, y, col)
    # Copper rivet securing foot bracket to horn belly
    put(img, cx, y_top + 1, C("brick", 6))


def build_lodge_horn_shaped_log_bin() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under flared log end and two feet
    draw_ellipse_shadow(img, 22.0, 27.8, 17.5, 2.8, C("asphalt", 0), C("asphalt", 1))
    draw_ellipse_shadow(img, 16.5, 28.5, 4.5, 1.6, C("asphalt", 0), C("asphalt", 1))
    draw_ellipse_shadow(img, 30.5, 27.8, 4.5, 1.6, C("asphalt", 0), C("asphalt", 1))

    # 2. Recessed back-side support foot hints for 3/4 depth
    for y in range(23, 27):
        for x in range(12, 16):
            put(img, x, y, C("darkwood", 0) if (x == 12 or y == 26) else C("darkwood", 2))
    for y in range(22, 26):
        for x in range(25, 29):
            put(img, x, y, C("darkwood", 0) if (x == 25 or y == 25) else C("darkwood", 2))

    # 3. Precompute curved horn body pixels by marching t from 1.0 (curled tip) down to 0.01 (flared mouth)
    # Track material ("wood" or "copper"), normal coord s_n, and t per pixel
    horn_pixels: dict[tuple[int, int], tuple[str, float, float]] = {}

    samples = 260
    for step in range(samples + 1):
        t = 1.0 - (step / samples) * 0.99  # 1.0 -> 0.01
        sx, sy = horn_bezier(t)
        tx, ty = horn_tangent(t)
        # Normal pointing toward top/top-left light source
        n_up_x, n_up_y = ty, -tx
        rad = horn_radius(t)
        rad_t = rad * 0.48

        if t >= 0.79 or (0.67 <= t <= 0.73) or (0.37 <= t <= 0.43) or t <= 0.075:
            mat = "copper"
        else:
            mat = "wood"

        x_min = max(0, int(sx - rad - 2))
        x_max = min(47, int(sx + rad + 2))
        y_min = max(0, int(sy - rad - 2))
        y_max = min(31, int(sy + rad + 2))

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx, dy = x - sx, y - sy
                proj_t = dx * tx + dy * ty
                proj_n = -(dx * n_up_x + dy * n_up_y)  # -rad at top-left, +rad at bottom-right
                d = math.hypot(proj_t / max(0.6, rad_t), proj_n / max(0.6, rad))
                if d <= 1.0:
                    s_n = max(-1.0, min(1.0, proj_n / max(0.6, rad)))
                    horn_pixels[(x, y)] = (mat, s_n, t)

    # Add round copper finial knob at the upturned tip (40.3, 4.6)
    fcx, fcy, fr = 40.3, 4.6, 2.1
    for y in range(2, 8):
        for x in range(38, 44):
            d = math.hypot(x - fcx, y - fcy) / fr
            if d <= 1.0:
                s_n = ((x - fcx) * 0.6 + (y - fcy) * 0.8) / fr
                horn_pixels[(x, y)] = ("copper", s_n, 1.0)

    def shade_horn_pixel(x: int, y: int, mat: str, s_n: float, t: float, mask_set: set) -> tuple[int, int, int, int]:
        is_silhouette = any(
            (x + dx, y + dy) not in mask_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if mat == "copper":
            if is_silhouette:
                return C("brick", 0)
            # Dark relief seam bordering wood
            for dx, dy in ((-1, 0), (1, 0)):
                nb = horn_pixels.get((x + dx, y + dy))
                if nb is not None and nb[0] == "wood" and s_n > -0.3:
                    return C("brick", 1)
            if -0.78 <= s_n < -0.42:
                return C("aka", 7)
            elif s_n < -0.15:
                return C("brick", 6) if s_n < -0.30 else C("brick", 5)
            elif s_n < 0.35:
                return C("brick", 4)
            else:
                return C("brick", 2)
        else:
            if is_silhouette:
                return C("wood", 0)
            # Longitudinal barrel/horn stave grooves
            if -0.26 <= s_n < -0.16:
                return C("wood", 2)
            if 0.30 <= s_n < 0.40:
                return C("wood", 1)

            # Top plane (~38% of height) brightly lit from top-left
            if s_n < -0.26:
                if -0.72 <= s_n < -0.46 and t < 0.68:
                    return C("wood", 6)
                return C("wood", 5) if t < 0.72 else C("wood", 4)
            elif s_n < 0.06:
                return C("wood", 5) if (s_n < -0.10 and t < 0.45) else C("wood", 4)
            elif s_n < 0.30:
                return C("wood", 3)
            elif s_n < 0.65:
                return C("wood", 2)
            else:
                return C("wood", 1)

    horn_mask = set(horn_pixels.keys())
    for (x, y), (mat, s_n, t) in horn_pixels.items():
        put(img, x, y, shade_horn_pixel(x, y, mat, s_n, t, horn_mask))

    # Copper rivets along the mid-belly hoop and upper binding
    for rx_p, ry_p in ((29, 15), (29, 20), (39, 13)):
        if (rx_p, ry_p) in horn_mask:
            put(img, rx_p, ry_p, C("aka", 7))

    # 4. Flared open mouth at t=0.0 (left end): copper collar + deep dark interior
    mx0, my0 = horn_bezier(0.0)
    mtx, mty = horn_tangent(0.0)
    mnx, mny = mty, -mtx
    m_ry = horn_radius(0.0)
    m_rx = m_ry * 0.48

    mouth_rim_front: list[tuple[int, int, tuple[int, int, int, int]]] = []

    for y in range(5, 27):
        for x in range(6, 20):
            dx, dy = x - mx0, y - my0
            pt = dx * mtx + dy * mty
            pn = -(dx * mnx + dy * mny)
            rm = math.hypot(pt / m_rx, pn / m_ry)
            if rm <= 1.03:
                s_n = max(-1.0, min(1.0, pn / m_ry))
                if rm >= 0.80:
                    # Flared copper mouth rim
                    if rm >= 0.93:
                        col = C("brick", 0)
                    elif s_n < -0.35:
                        col = C("aka", 7) if pt < 0 else C("brick", 6)
                    elif s_n < 0.20:
                        col = C("brick", 5)
                    else:
                        col = C("brick", 2)
                    put(img, x, y, col)
                    # Save the NEAR (front-right, pt > 0.3) arc of the flared mouth rim
                    # to overlap the inner bases of the split logs
                    if pt > 0.35:
                        mouth_rim_front.append((x, y, col))
                else:
                    # Deep shaded interior cavity of the horn bin
                    put(img, x, y, C("darkwood", 0) if s_n < 0.3 else C("darkwood", 1))

    # 5. Split firewood logs packed inside the flared mouth & jutting out front-left
    draw_split_log(img, 16, 10, 6, 10, bark_on_top=True)
    draw_split_log(img, 16, 13, 4, 13, bark_on_top=False)
    draw_split_log(img, 15, 16, 3, 17, bark_on_top=True)
    draw_split_log(img, 17, 17, 7, 18, bark_on_top=False)
    draw_split_log(img, 16, 21, 5, 22, bark_on_top=False)

    # 6. Re-stamp the near (front-right) copper rim lip & adjacent horn wall over inner log bases
    for (x, y), (mat, s_n, t) in horn_pixels.items():
        dx, dy = x - mx0, y - my0
        pt = dx * mtx + dy * mty
        if pt > 1.6:
            put(img, x, y, shade_horn_pixel(x, y, mat, s_n, t, horn_mask))

    for x, y, col in mouth_rim_front:
        put(img, x, y, col)

    # 7. Two sturdy carved front feet supporting the curved horn bin
    draw_horn_foot(img, 17, 23, 29)
    draw_horn_foot(img, 31, 22, 28)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) == (0, 0, 0):
                x, y = idx % expected_size[0], idx // expected_size[0]
                raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
            if (r, g, b) not in ALLOWED_RGB:
                x, y = idx % expected_size[0], idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-huntsmans-sketch-stool", (32, 32), build_huntsmans_sketch_stool()),
        ("fa-snowshoe-stringing-basket", (32, 16), build_snowshoe_stringing_basket()),
        ("fa-lodge-horn-shaped-log-bin", (48, 32), build_lodge_horn_shaped_log_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()