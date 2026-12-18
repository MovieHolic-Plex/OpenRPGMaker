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


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def is_mask_border(mask: list[list[bool]], x: int, y: int, w: int, h: int) -> bool:
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def make_mask(w: int, h: int, pred) -> list[list[bool]]:
    return [[bool(pred(x, y)) for x in range(w)] for y in range(h)]


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely empty")


def draw_scallop_bass_drum() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    blue = PAL["blue"]
    brass = PAL["yellow"]
    cream = PAL["cream"]
    oak = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Opaque grounded contact shadow under drum and two oak feet
    def shadow_pred(x: int, y: int) -> bool:
        d_main = ((x - 15.5) / 11.4) ** 2 + ((y - 28.8) / 1.85) ** 2
        d_left = ((x - 7.0) / 3.8) ** 2 + ((y - 28.9) / 1.55) ** 2
        d_right = ((x - 24.0) / 3.8) ** 2 + ((y - 28.9) / 1.55) ** 2
        return min(d_main, d_left, d_right) <= 1.0

    sh_mask = make_mask(w, h, shadow_pred)
    for y in range(h):
        for x in range(w):
            if sh_mask[y][x]:
                if is_mask_border(sh_mask, x, y, w, h):
                    put_px(img, x, y, pave[0])
                else:
                    put_px(img, x, y, ink[0])

    # 2. Tilted 3/4 top-down cylindrical barrel (rear brass hoop + blue wooden shell)
    def barrel_bounds(x: int) -> tuple[float, float, float]:
        dx = (x - 15.5) / 10.6
        if abs(dx) > 1.0:
            return dx, 99.0, -99.0
        s = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rear = 10.0 - 8.0 * s
        y_front = 18.2 - 8.2 * s
        return dx, y_rear, y_front

    def barrel_pred(x: int, y: int) -> bool:
        dx, y_rear, y_front = barrel_bounds(x)
        if abs(dx) > 1.0:
            return False
        return math.floor(y_rear + 0.35) <= y <= math.ceil(y_front + 2.0)

    barrel_mask = make_mask(w, h, barrel_pred)
    for y in range(h):
        for x in range(w):
            if not barrel_mask[y][x]:
                continue
            dx, y_rear, y_front = barrel_bounds(x)
            dist_rear = y - y_rear
            t = dist_rear / max(1.0, (y_front - y_rear))
            border = is_mask_border(barrel_mask, x, y, w, h)

            if dist_rear <= 2.15:
                # Rear brass rim
                if border:
                    col = brass[0]
                elif -0.62 <= dx < -0.18:
                    col = brass[5] if dist_rear <= 1.3 else brass[4]
                elif -0.88 <= dx < -0.62 or -0.18 <= dx < 0.30:
                    col = brass[3]
                elif 0.30 <= dx < 0.72 or dx < -0.88:
                    col = brass[2]
                else:
                    col = brass[1]
                put_px(img, x, y, col)
            else:
                # Blue cylindrical drum shell top plane
                if border:
                    col = blue[0]
                else:
                    if -0.52 <= dx <= -0.32 and 0.36 <= t <= 0.76:
                        idx = 5
                    elif -0.68 <= dx < -0.18:
                        idx = 4
                    elif -0.86 <= dx < -0.68 or -0.18 <= dx < 0.22:
                        idx = 3
                    elif 0.22 <= dx < 0.62 or dx < -0.86:
                        idx = 2
                    else:
                        idx = 1

                    # Subtle recessed shadow seam next to rear brass hoop
                    if dist_rear <= 3.05:
                        idx = max(1, idx - 1)
                    # Painted wood stave texture lines
                    elif int(round(dx * 7.0)) in (-3, 0, 3) and (x + y) % 2 == 0:
                        idx = max(1, idx - 1)

                    col = blue[idx]
                put_px(img, x, y, col)

    # Brass tension rods across the blue drum barrel aligned with upper/side scallops
    for y in range(4, 12):
        # Upper-left tension rod
        lx = 10 if y >= 7 else 11
        if barrel_mask[y][lx] and not is_mask_border(barrel_mask, lx, y, w, h):
            put_px(img, lx, y, brass[4])
        if barrel_mask[y][lx + 1] and not is_mask_border(barrel_mask, lx + 1, y, w, h):
            put_px(img, lx + 1, y, brass[2])
        # Upper-right tension rod
        rx = 21 if y >= 7 else 20
        if barrel_mask[y][rx] and not is_mask_border(barrel_mask, rx, y, w, h):
            put_px(img, rx, y, brass[3])
        if barrel_mask[y][rx + 1] and not is_mask_border(barrel_mask, rx + 1, y, w, h):
            put_px(img, rx + 1, y, brass[1])

    for y in range(11, 16):
        if barrel_mask[y][6] and not is_mask_border(barrel_mask, 6, y, w, h):
            put_px(img, 6, y, brass[3])
        if barrel_mask[y][25] and not is_mask_border(barrel_mask, 25, y, w, h):
            put_px(img, 25, y, brass[2])

    # 3. Two sturdy carved oak feet supporting the tilted drum (in the lower-left and lower-right valleys)
    def left_foot_pred(x: int, y: int) -> bool:
        if y == 24:
            return 6 <= x <= 10
        if y == 25:
            return 5 <= x <= 10
        if 26 <= y <= 28:
            return 4 <= x <= 10
        if y == 29:
            return 5 <= x <= 9
        return False

    def right_foot_pred(x: int, y: int) -> bool:
        return left_foot_pred(31 - x, y)

    lf_mask = make_mask(w, h, left_foot_pred)
    rf_mask = make_mask(w, h, right_foot_pred)

    for y in range(24, 30):
        for x in range(4, 11):
            if not lf_mask[y][x]:
                continue
            if is_mask_border(lf_mask, x, y, w, h):
                col = oak[0]
            elif y <= 26:
                # 3/4 top step of carved oak foot
                col = oak[6] if x <= 7 else oak[5]
            elif y == 27:
                col = oak[4] if x <= 7 else oak[3]
            else:
                col = oak[3] if x <= 6 else oak[2]
            put_px(img, x, y, col)

        for x in range(21, 28):
            if not rf_mask[y][x]:
                continue
            if is_mask_border(rf_mask, x, y, w, h):
                col = oak[0]
            elif y <= 26:
                col = oak[5] if x <= 24 else oak[4]
            elif y == 27:
                col = oak[3] if x <= 24 else oak[2]
            else:
                col = oak[2] if x <= 24 else oak[1]
            put_px(img, x, y, col)

    # 4. Front brass rim with FIVE BROAD SCALLOPS framing the forward-facing cream hide head
    def front_polar(x: int, y: int) -> tuple[float, float, float, float, float]:
        ux = (x - 15.5) / 1.06
        uy = (y - 18.2) / 0.93
        r = math.hypot(ux, uy)
        theta = math.atan2(uy, ux)
        wave = 0.5 * (1.0 + math.cos(5.0 * (theta - math.pi / 2.0)))
        lobe = wave ** 0.78
        r_rim = 8.05 + 2.80 * lobe
        r_head = 6.45 - 0.55 * lobe
        return r, theta, lobe, r_rim, r_head

    rim_mask = make_mask(w, h, lambda x, y: front_polar(x, y)[0] <= front_polar(x, y)[3])
    head_mask = make_mask(w, h, lambda x, y: front_polar(x, y)[0] <= front_polar(x, y)[4])

    for y in range(h):
        for x in range(w):
            if not rim_mask[y][x]:
                continue
            r, theta, lobe, r_rim, r_head = front_polar(x, y)

            if head_mask[y][x]:
                # Cream hide drumhead
                if is_mask_border(head_mask, x, y, w, h):
                    # Cast shadow under top-left brass bezel, warm rim shade on lower-right
                    if (x - 15.5) + (y - 18.2) < 1.5:
                        col = cream[1]
                    else:
                        col = cream[2]
                else:
                    ld = math.hypot((x - 13.2) / 4.8, (y - 15.8) / 4.4)
                    if ld < 0.55:
                        col = cream[6]
                    elif ld < 1.05:
                        col = cream[5]
                    elif ld < 1.65:
                        col = cream[4]
                    else:
                        col = cream[3]
                    # Subtle center hide grain / beater mark texture
                    if (x, y) in ((15, 18), (16, 19), (14, 19)):
                        col = cream[4]
                put_px(img, x, y, col)
            else:
                # Scalloped brass rim
                if is_mask_border(rim_mask, x, y, w, h):
                    col = brass[0]
                else:
                    # Directional top-left lighting + gleaming boss inside each of the 5 broad scallops
                    light_dir = -0.72 * math.cos(theta) - 0.69 * math.sin(theta)
                    mid_r = 0.5 * (r_head + r_rim)
                    in_boss = lobe > 0.62 and abs(r - mid_r) <= 1.05
                    if light_dir > 0.35:
                        col = brass[5] if in_boss else brass[4]
                    elif light_dir > -0.20:
                        col = brass[4] if in_boss else brass[3]
                    elif light_dir > -0.65:
                        col = brass[3] if in_boss else brass[2]
                    else:
                        col = brass[2] if in_boss else brass[1]
                put_px(img, x, y, col)

    # Crisp brass rivet highlight inside each of the 5 broad scallop lobes
    scallop_rivets = [
        (10, 11, brass[5]),  # top-left scallop
        (21, 11, brass[4]),  # top-right scallop
        (25, 20, brass[4]),  # mid-right scallop
        (15, 26, brass[4]),  # bottom-center scallop
        (6, 20, brass[5]),   # mid-left scallop
    ]
    for rx, ry, rcol in scallop_rivets:
        put_px(img, rx, ry, rcol)

    return img


def draw_oar_footed_cradle() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    blue = PAL["blue"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under the two oar-blade rocker feet and low crib
    def shadow_pred(x: int, y: int) -> bool:
        d_left = ((x - 6.0) / 5.4) ** 2 + ((y - 29.0) / 1.8) ** 2
        d_right = ((x - 41.0) / 5.4) ** 2 + ((y - 29.0) / 1.8) ** 2
        d_mid = ((x - 23.5) / 16.5) ** 2 + ((y - 28.4) / 1.45) ** 2
        return min(d_left, d_right, d_mid) <= 1.0

    sh_mask = make_mask(w, h, shadow_pred)
    for y in range(h):
        for x in range(w):
            if sh_mask[y][x]:
                if is_mask_border(sh_mask, x, y, w, h):
                    put_px(img, x, y, pave[0])
                elif 12 <= x <= 35 and y == 28:
                    put_px(img, x, y, asphalt[0])
                else:
                    put_px(img, x, y, ink[0])

    # 2. Back cedar rail of the low crib (x=10..37, y=5..9)
    for y in range(5, 10):
        for x in range(10, 38):
            if y == 5:
                col = cedar[0]
            elif y == 6:
                if 13 <= x <= 20 or 24 <= x <= 26:
                    col = cedar[6]
                elif x <= 29:
                    col = cedar[5]
                else:
                    col = cedar[4]
            elif y == 7:
                col = cedar[4] if x <= 27 else cedar[3]
            elif y == 8:
                col = cedar[2] if x <= 26 else cedar[1]
            else:
                col = cedar[0]
            put_px(img, x, y, col)

    # 3. Cream mattress visible inside the open top plane (y=9..15) + recessed front edge behind slat gaps (y=18..23)
    for y in range(9, 16):
        for x in range(10, 38):
            if y == 9:
                col = cream[1] if (x <= 12 or x >= 35) else cream[2]
            elif 11 <= x <= 18 and 10 <= y <= 14:
                # Plump cream bolster pillow at the left head of the mattress
                if x == 18 or y == 14:
                    col = cream[3]
                elif x <= 15 and y <= 11:
                    col = cream[6]
                elif y <= 13 and x <= 17:
                    col = cream[5]
                else:
                    col = cream[4]
            elif x == 19 and 10 <= y <= 14:
                # Soft crease next to pillow
                col = cream[2] if y >= 13 else cream[3]
            else:
                # Main quilted cream mattress top plane
                if y == 15:
                    col = cream[2] if x >= 31 else cream[3]
                elif x <= 27 and y <= 11:
                    col = cream[6]
                elif x <= 31 and y <= 13:
                    col = cream[5]
                elif x <= 34:
                    col = cream[4]
                else:
                    col = cream[3]

                # Quilted tuft dimples
                if (x, y) in ((23, 12), (28, 12), (33, 12)):
                    col = cream[3]
                elif (x, y) in ((24, 12), (29, 12), (34, 12)):
                    col = cream[6]
            put_px(img, x, y, col)

    # Recessed mattress front edge & dark crib bed frame visible through slat gaps
    for y in range(18, 24):
        for x in range(11, 37):
            if y == 18:
                col = cream[0]
            elif y <= 20:
                col = cream[2] if x <= 25 else cream[1]
            elif y == 21:
                col = cream[1] if x <= 23 else cream[0]
            elif y == 22:
                col = cedar[1]
            else:
                col = cedar[0]
            put_px(img, x, y, col)

    # 4. Near-side cedar rails & THREE THICK SLATS across the near side
    # Top front cedar rail (y=15..18)
    for y in range(15, 19):
        for x in range(10, 38):
            if y == 15:
                col = cedar[1] if 12 <= x <= 35 else cedar[0]
            elif y == 16:
                if x <= 21:
                    col = cedar[6]
                elif x <= 30:
                    col = cedar[5]
                else:
                    col = cedar[4]
            elif y == 17:
                if x in (16, 25) :
                    col = cedar[4]
                elif x <= 27:
                    col = cedar[3]
                else:
                    col = cedar[2]
            else:
                col = cedar[0]
            put_px(img, x, y, col)

    # Bottom front cedar rail (y=24..26)
    for y in range(24, 27):
        for x in range(10, 38):
            if y == 24:
                col = cedar[4] if x <= 26 else cedar[3]
            elif y == 25:
                col = cedar[3] if x <= 25 else cedar[2]
            else:
                col = cedar[0]
            put_px(img, x, y, col)

    # Three thick vertical cedar slats (each 5px wide, evenly spaced across x=11..36)
    slat_starts = [13, 21, 29]
    for sx in slat_starts:
        for y in range(18, 25):
            for dx in range(5):
                x = sx + dx
                if dx == 0 or dx == 4:
                    col = cedar[0]
                elif y == 18:
                    col = cedar[2] if dx == 1 else cedar[1]
                elif y == 24:
                    col = cedar[3] if dx == 1 else cedar[2]
                else:
                    if dx == 1:
                        col = cedar[5] if sx < 29 else cedar[4]
                    elif dx == 2:
                        col = cedar[3] if (y == 21 and sx == 21) else cedar[4]
                    else:
                        col = cedar[2] if y >= 22 else cedar[3]
                put_px(img, x, y, col)

    # 5. Two broad blue oar blades forming the left & right ends and rocker feet of the crib
    def left_oar_span(y: int) -> tuple[int, int]:
        if 2 <= y <= 4:
            return (4, 7)     # Short cylindrical oar shaft finial
        if 5 <= y <= 6:
            return (4, 7)     # Leather/brass oar throat collar
        if y == 7:
            return (3, 8)     # Flaring oar throat shoulders
        if 8 <= y <= 9:
            return (2, 10)    # Broadening blade meeting back cedar rail
        if 10 <= y <= 14:
            return (2, 10)    # 3/4 angled broad upper blade
        if 15 <= y <= 26:
            return (1, 10)    # Full broad flat blue paddle blade
        if y == 27:
            return (2, 10)    # Curved rocker paddle tip
        if y == 28:
            return (3, 9)     # Rounded rocker bottom arc
        if y == 29:
            return (4, 8)     # Grounded oar-foot rocker base
        return (99, -99)

    def left_oar_pred(x: int, y: int) -> bool:
        x0, x1 = left_oar_span(y)
        return x0 <= x <= x1

    def right_oar_pred(x: int, y: int) -> bool:
        return left_oar_pred(47 - x, y)

    lo_mask = make_mask(w, h, left_oar_pred)
    ro_mask = make_mask(w, h, right_oar_pred)

    # Paint Left Blue Oar Blade
    for y in range(2, 30):
        for x in range(1, 12):
            if not lo_mask[y][x]:
                continue
            border = is_mask_border(lo_mask, x, y, w, h)
            x0, x1 = left_oar_span(y)

            if 5 <= y <= 6:
                # Brass/cedar collar band at oar throat
                if x == x0 or x == x1:
                    col = brass[0]
                elif x == x0 + 1:
                    col = brass[4]
                else:
                    col = brass[3] if y == 5 else brass[2]
            elif border:
                col = blue[0]
            elif y == 3:
                # 3/4 top cap of oar shaft finial
                col = blue[5] if x == 5 else blue[4]
            elif y == 4:
                col = blue[4] if x == 5 else blue[2]
            else:
                # 3/4 top-plane bevel along flaring shoulders (y=7..15)
                if 7 <= y <= 15 and (x == x0 + 1 or (x == x1 - 1 and y <= 14)):
                    col = blue[5] if x == x0 + 1 else blue[4]
                # Raised central oar spine ridge down middle of broad paddle (y=7..21)
                elif 7 <= y <= 21 and x == 5:
                    col = blue[5] if y <= 15 else blue[4]
                elif 7 <= y <= 21 and x == 6:
                    col = blue[1] if y >= 15 else blue[2]
                else:
                    # Broad flat blue paddle face shading (top-left lit, lower-right shaded)
                    if x <= 4 and y <= 20:
                        col = blue[4]
                    elif x <= 7 and y <= 23:
                        col = blue[3]
                    elif y <= 26 and x <= 8:
                        col = blue[2]
                    else:
                        col = blue[1]
            put_px(img, x, y, col)

    # Paint Right Blue Oar Blade
    for y in range(2, 30):
        for x in range(36, 47):
            if not ro_mask[y][x]:
                continue
            border = is_mask_border(ro_mask, x, y, w, h)
            x0, x1 = 47 - left_oar_span(y)[1], 47 - left_oar_span(y)[0]

            if 5 <= y <= 6:
                if x == x0 or x == x1:
                    col = brass[0]
                elif x == x0 + 1:
                    col = brass[4]
                else:
                    col = brass[3] if y == 5 else brass[1]
            elif border:
                col = blue[0]
            elif y == 3:
                col = blue[4] if x == 41 else blue[3]
            elif y == 4:
                col = blue[3] if x == 41 else blue[2]
            else:
                # 3/4 top-plane bevel along flaring shoulders (y=7..15)
                if 7 <= y <= 15 and (x == x0 + 1 or (x == x1 - 1 and y <= 12)):
                    col = blue[4] if x == x0 + 1 else blue[3]
                # Raised central oar spine ridge (x=41..42, y=7..21)
                elif 7 <= y <= 21 and x == 41:
                    col = blue[4] if y <= 15 else blue[3]
                elif 7 <= y <= 21 and x == 42:
                    col = blue[1]
                else:
                    if x <= 40 and y <= 19:
                        col = blue[3]
                    elif x <= 43 and y <= 24:
                        col = blue[2]
                    else:
                        col = blue[1]
            put_px(img, x, y, col)

    # Small brass mortise bolts joining the cedar rails into the two blue oar blades
    for bx, by in ((9, 16), (9, 25), (38, 16), (38, 25)):
        put_px(img, bx, by, brass[4])

    return img


def draw_inverted_bottle_waterer() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    blue = PAL["blue"]
    tile = PAL["tile"]
    green = PAL["green"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under stoneware trough
    def shadow_pred(x: int, y: int) -> bool:
        return ((x - 15.5) / 11.8) ** 2 + ((y - 28.7) / 2.1) ** 2 <= 1.0

    sh_mask = make_mask(w, h, shadow_pred)
    for y in range(h):
        for x in range(w):
            if sh_mask[y][x]:
                if is_mask_border(sh_mask, x, y, w, h):
                    put_px(img, x, y, pave[0])
                else:
                    put_px(img, x, y, ink[0])

    # 2. Blue stoneware trough (3/4 top rim + interior basin + sturdy glazed front wall & foot ring)
    def trough_outer_pred(x: int, y: int) -> bool:
        d_top = ((x - 15.5) / 12.4) ** 2 + ((y - 18.8) / 5.3) ** 2
        if d_top <= 1.0:
            return True
        if 18.8 <= y <= 24.8:
            t = (y - 18.8) / 6.0
            rx = 12.4 - 0.8 * t
            if abs(x - 15.5) <= rx:
                return True
        d_bot = ((x - 15.5) / 11.6) ** 2 + ((y - 24.8) / 4.3) ** 2
        return y >= 22 and d_bot <= 1.0

    def trough_inner_pred(x: int, y: int) -> bool:
        return ((x - 15.5) / 10.1) ** 2 + ((y - 19.0) / 3.9) ** 2 <= 1.0

    def water_pred(x: int, y: int) -> bool:
        return ((x - 15.5) / 9.8) ** 2 + ((y - 19.4) / 3.6) ** 2 <= 1.0

    tr_mask = make_mask(w, h, trough_outer_pred)
    in_mask = make_mask(w, h, trough_inner_pred)
    wa_mask = make_mask(w, h, water_pred)

    for y in range(h):
        for x in range(w):
            if not tr_mask[y][x]:
                continue
            border = is_mask_border(tr_mask, x, y, w, h)
            d_top = math.hypot((x - 15.5) / 12.4, (y - 18.8) / 5.3)

            if border:
                col = blue[0]
            elif in_mask[y][x]:
                if wa_mask[y][x]:
                    # Open basin of water (before bottle plunges neck-down into rear-center)
                    if is_mask_border(wa_mask, x, y, w, h) and y <= 19:
                        col = glass[2]
                    else:
                        wd = math.hypot((x - 14.0) / 8.5, (y - 21.2) / 2.8)
                        if wd < 0.55:
                            col = glass[5]
                        elif wd < 0.95:
                            col = glass[4]
                        else:
                            col = glass[3]
                else:
                    # Concave inner stoneware wall above waterline (left shaded, right catches top-left light)
                    if x < 14:
                        col = blue[1]
                    elif x < 20:
                        col = blue[2]
                    else:
                        col = blue[3]
            elif d_top <= 1.03:
                # Thick rolled stoneware top rim
                if x <= 11 and y <= 21:
                    col = blue[5]
                elif x <= 18 and y <= 23:
                    col = blue[4]
                elif x <= 23:
                    col = blue[3]
                else:
                    col = blue[2]
            else:
                # Front exterior glazed stoneware wall & impressed ceramic band
                dx = (x - 15.5) / 11.8
                # Horizontal impressed stoneware groove follow-curve
                y_rim_front = 18.8 + 5.3 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
                depth_below_rim = y - y_rim_front

                if dx < -0.55:
                    idx = 3
                elif dx < -0.15:
                    idx = 4
                elif dx < 0.30:
                    idx = 3
                elif dx < 0.68:
                    idx = 2
                else:
                    idx = 1

                if 1.6 <= depth_below_rim <= 2.4:
                    # Impressed stoneware potter's groove
                    col = tile[2] if idx <= 2 else tile[3]
                elif 2.4 < depth_below_rim <= 3.2 and idx >= 3:
                    # Glaze catchlight along lower lip of groove
                    col = blue[min(5, idx + 1)]
                else:
                    col = blue[idx]
            put_px(img, x, y, col)

    # Subtle submerged bottle-mouth shadow dimly visible beneath the water surface
    for y in range(18, 22):
        for x in range(12, 20):
            if ((x - 15.5) / 3.4) ** 2 + ((y - 19.6) / 1.35) ** 2 <= 1.0 and wa_mask[y][x]:
                put_px(img, x, y, glass[2])

    # 3. Broad green glass bottle standing neck-down in the rear-center of the trough
    def bottle_radius(yc: float) -> float:
        if yc <= 13.0:
            return 7.6
        if yc <= 17.0:
            # Smooth shoulder curve from broad 7.6px body down to 3.3px neck
            t = (yc - 13.0) / 4.0
            s = t * t * (3.0 - 2.0 * t)
            return 7.6 - 4.3 * s
        return 3.3

    def bottle_sample(x: int, y: int) -> tuple[bool, float, float]:
        # Test flat top ellipse first, then sweep 3D cross-sections from neck (yc=18.6) up to top (yc=5.2)
        best_yc = -1.0
        for step in range(0, 55):
            yc = 5.2 + (18.6 - 5.2) * (step / 54.0)
            rx = bottle_radius(yc)
            ry = 3.3 if step == 0 else 0.42 * rx
            d = ((x - 15.5) / rx) ** 2 + ((y - yc) / ry) ** 2
            if d <= 1.0:
                best_yc = yc
                break
        if best_yc < 0.0:
            return False, 0.0, 0.0
        rx = bottle_radius(best_yc)
        dx = (x - 15.5) / rx
        return True, best_yc, dx

    bot_info = [[bottle_sample(x, y) for x in range(w)] for y in range(h)]
    bot_mask = [[bot_info[y][x][0] for x in range(w)] for y in range(h)]

    for y in range(h):
        for x in range(w):
            if not bot_mask[y][x]:
                continue
            _, yc, dx = bot_info[y][x]
            border = is_mask_border(bot_mask, x, y, w, h)
            d_top = math.hypot((x - 15.5) / 7.6, (y - 5.2) / 3.3)

            if border:
                # Submerged bottom edge of neck meets water softly in dark green/teal
                if y >= 19 and wa_mask[y][x]:
                    col = teal[1]
                else:
                    col = green[0]
            elif d_top <= 1.02:
                # Flat upturned glass bottom catching sunlight at the top of the bottle
                if d_top >= 0.82:
                    # Thick beveled glass rim of the flat bottom
                    if y >= 5 and x <= 16:
                        col = white[5] if 10 <= x <= 13 else green[5]
                    elif y >= 5:
                        col = green[4]
                    else:
                        col = green[4] if x <= 14 else green[3]
                else:
                    # Flat glass disk plane + diagonal light-catching sheen
                    slash = (x - 14.2) + 1.55 * (y - 5.0)
                    if -0.85 <= slash <= 0.45:
                        col = white[6] if -0.35 <= slash <= 0.15 else cwhite[5]
                    elif -2.2 <= slash < -0.85 or (1.5 <= slash <= 2.3 and y >= 5):
                        col = green[5]
                    elif 0.40 <= d_top <= 0.56:
                        # Subtle circular glass punt ring
                        col = green[2] if (x + y) < 19 else green[4]
                    else:
                        col = green[4] if x <= 15 else green[3]
            else:
                # Cylindrical broad green glass body & tapered neck-down shoulders
                # Internal gravity-held water level curve inside the bottle around y_meniscus
                rx_here = bottle_radius(yc)
                y_meniscus = 10.6 + 1.3 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
                on_meniscus = abs(y - y_meniscus) <= 0.55 and yc <= 13.5
                below_water_inside = y > y_meniscus

                if -0.78 <= dx <= -0.52:
                    # Crisp left cylindrical glass refraction highlight bar
                    col = cwhite[5] if (-0.68 <= dx <= -0.60 and 9 <= y <= 13) else green[5]
                elif -0.52 < dx <= -0.18:
                    col = green[5] if on_meniscus else (green[3] if below_water_inside else green[4])
                elif -0.18 < dx <= 0.32:
                    col = green[4] if on_meniscus else (green[2] if below_water_inside else green[3])
                elif 0.32 < dx <= 0.68:
                    col = teal[4] if on_meniscus else (green[1] if below_water_inside else green[2])
                elif 0.68 < dx <= 0.84 and yc <= 15.0:
                    # Secondary glass rim bounce-light inside right contour
                    col = green[3] if not below_water_inside else green[2]
                else:
                    col = green[1]

                # Tiny rising air bubbles inside the inverted water bottle
                if (x, y) in ((15, 16), (14, 13)):
                    col = cwhite[5]
                elif (x, y) in ((16, 15), (15, 12)):
                    col = green[5]

            put_px(img, x, y, col)

    # Extra crisp specular sparkle on the flat glass bottom edge
    put_px(img, 11, 7, white[6])
    put_px(img, 12, 7, white[6])

    # 4. Gleaming water ripples & meniscus highlights across the open crescent of water at the front
    # Bright water collar ring where the inverted bottle neck meets the water surface
    for wx, wy, wcol in (
        (11, 19, glass[6]),
        (12, 20, cwhite[5]),
        (13, 20, glass[6]),
        (17, 20, glass[6]),
        (19, 19, glass[5]),
        # Left & right crescent horns shimmer
        (8, 19, glass[6]),
        (9, 20, glass[6]),
        (22, 20, glass[5]),
        (23, 19, glass[5]),
        # Open front crescent water highlight arc
        (11, 21, glass[6]),
        (12, 22, cwhite[5]),
        (13, 22, cwhite[5]),
        (14, 22, glass[6]),
        (15, 22, glass[6]),
        (18, 22, glass[6]),
        (19, 21, glass[5]),
    ):
        if wa_mask[wy][wx] and not bot_mask[wy][wx]:
            put_px(img, wx, wy, wcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-scallop-bass-drum", (32, 32), draw_scallop_bass_drum()),
        ("fa-harbor-oar-footed-cradle", (48, 32), draw_oar_footed_cradle()),
        ("fa-harbor-inverted-bottle-waterer", (32, 32), draw_inverted_bottle_waterer()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()