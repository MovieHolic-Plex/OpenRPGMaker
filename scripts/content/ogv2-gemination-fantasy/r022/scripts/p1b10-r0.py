import math
import os
import pathlib
import random
import sys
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def fill_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]
) -> None:
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(img.height, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(img.width, int(math.ceil(cx + rx + 2)))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, color)


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def draw_wicker_demijohn() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 15.5

    # Opaque grounded contact shadow at bottom-right base
    fill_ellipse(img, 16.2, 28.8, 7.6, 1.9, C("asphalt", 1))
    fill_ellipse(img, 16.0, 28.5, 6.4, 1.4, C("ink", 0))

    # 1. Broad green glass shoulders & short neck (visible 3/4 upper dome before wicker collar)
    glass_hw = {
        4: 3.6,
        5: 4.6,
        6: 3.6,
        7: 4.6,
        8: 6.6,
        9: 7.8,
        10: 8.8,
        11: 9.6,
        12: 9.6,
        13: 9.6,
        14: 9.6,
        15: 9.6,
        16: 9.6,
    }
    for y, hw in glass_hw.items():
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            if x == x_min or x == x_max:
                put(img, x, y, C("green", 0))
            elif y >= 8:
                nx = (x - cx) / hw
                d_spec = math.hypot((nx + 0.42) * 1.15, (y - 9.8) / 3.8)
                if d_spec < 0.30:
                    col = C("green", 5)
                elif d_spec < 0.62:
                    col = C("green", 4)
                elif d_spec < 1.05 and nx < 0.28:
                    col = C("green", 3)
                elif x == x_max - 1 and 10 <= y <= 14:
                    col = C("green", 2)  # glass rim bounce reflection
                elif nx < 0.52:
                    col = C("green", 2)
                else:
                    col = C("green", 1)
                put(img, x, y, col)

    # Subtle hollow liquid/inner-wall arc inside the sloping glass dome
    for x in range(11, 21):
        iy = int(round(11.6 + 1.8 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 5.5) ** 2))))
        if x < 15:
            put(img, x, iy, C("green", 3))
        else:
            put(img, x, iy, C("green", 1))

    # Crisp glass lip ring (y=4..7) in 3/4 perspective
    hline(img, 12, 19, 4, C("green", 0))
    lip_y5 = [
        (11, 0), (12, 3), (13, 5), (14, 5), (15, 4),
        (16, 4), (17, 3), (18, 2), (19, 1), (20, 0),
    ]
    for x, s in lip_y5:
        put(img, x, 5, C("green", s))
    neck_y6 = [(12, 0), (13, 3), (14, 4), (15, 2), (16, 2), (17, 1), (18, 1), (19, 0)]
    for x, s in neck_y6:
        put(img, x, 6, C("green", s))
    neck_y7 = [
        (11, 0), (12, 3), (13, 4), (14, 4), (15, 3),
        (16, 3), (17, 2), (18, 2), (19, 1), (20, 0),
    ]
    for x, s in neck_y7:
        put(img, x, 7, C("green", s))
    # Specular 2px glint on top-left shoulder
    put(img, 10, 9, C("green", 5))
    put(img, 11, 9, C("green", 5))
    put(img, 10, 10, C("green", 5))

    # 2. Cork stopper seated in short glass neck (y=1..4) with visible 3/4 top plane
    hline(img, 14, 17, 1, C("cedar", 0))
    cork_y2 = [(13, 0), (14, 6), (15, 6), (16, 5), (17, 4), (18, 0)]
    for x, s in cork_y2:
        put(img, x, 2, C("cedar", s))
    cork_y3 = [(13, 0), (14, 5), (15, 4), (16, 3), (17, 2), (18, 0)]
    for x, s in cork_y3:
        put(img, x, 3, C("cedar", s))
    put(img, 13, 4, C("green", 0))
    put(img, 14, 4, C("cedar", 4))
    put(img, 15, 4, C("cedar", 3))
    put(img, 16, 4, C("cedar", 2))
    put(img, 17, 4, C("cedar", 1))
    put(img, 18, 4, C("green", 0))

    # 3. Bulbous wicker jacket with 3/4 elliptical collar wrapping around the waist
    wicker_hw = {
        12: 9.6,
        13: 9.6,
        14: 9.6,
        15: 9.6,
        16: 9.6,
        17: 9.6,
        18: 10.6,
        19: 10.6,
        20: 10.6,
        21: 10.6,
        22: 10.6,
        23: 9.6,
        24: 9.6,
        25: 8.6,
        26: 8.6,
        27: 7.6,
        28: 6.6,
        29: 4.6,
    }

    def collar_top(x: int) -> int:
        t = max(0.0, 1.0 - ((x - cx) / 10.2) ** 2)
        return int(round(12.0 + 3.6 * math.sqrt(t)))

    wicker_pixels: set[tuple[int, int]] = set()
    for y, hw in wicker_hw.items():
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            if y >= collar_top(x):
                wicker_pixels.add((x, y))

    for (x, y) in sorted(wicker_pixels):
        hw = wicker_hw[y]
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        ct = collar_top(x)

        is_bottom_edge = (x, y + 1) not in wicker_pixels
        is_side_edge = (x == x_min) or (x == x_max) or ((x - 1, y) not in wicker_pixels and y > ct + 1) or (
            (x + 1, y) not in wicker_pixels and y > ct + 1
        )
        if y == ct or is_bottom_edge or is_side_edge:
            put(img, x, y, C("straw", 0))
            continue

        nx = (x - cx) / hw
        # Base directional lighting rank (1=dark right/bottom, 4=lit top-left)
        if nx < -0.32 and y < 23:
            base_l = 4
        elif nx < 0.14 and y < 25:
            base_l = 3
        elif nx < 0.54 and y < 27:
            base_l = 2
        else:
            base_l = 1

        cy_rel = y - ct
        if cy_rel in (1, 2):
            # Thick braided rolled wicker collar rim
            twist = (x + y) % 3
            if twist == 0:
                s = min(5, base_l + 1)
            elif twist == 1:
                s = base_l
            else:
                s = max(1, base_l - 1)
            put(img, x, y, C("straw", s))
        elif cy_rel == 3:
            # Shadow crease directly beneath the rolled collar
            put(img, x, y, C("straw", max(1, base_l - 1)))
        else:
            # Curved 3/4 woven wicker ribs & horizontal cane bands
            band = (cy_rel - 4) % 3
            row_idx = (cy_rel - 4) // 3
            seg = (x + row_idx * 2) % 4
            if band == 2:
                s = max(1, base_l - 1)
            else:
                if seg == 0:
                    s = max(1, base_l - 1)
                elif seg == 1:
                    s = min(5, base_l + 1)
                else:
                    s = base_l
            put(img, x, y, C("straw", s))

    # 4. Two thick braided wicker handles at the sides (leaving clear open loop holes at x=5 and x=26)
    left_handle = {
        11: [(3, 0), (4, 0), (5, 0)],
        12: [(2, 0), (3, 5), (4, 4), (5, 3), (6, 4)],
        13: [(1, 0), (2, 5), (3, 4), (4, 3), (5, 0)],
        14: [(1, 0), (2, 4), (3, 3), (4, 0)],
        15: [(1, 0), (2, 5), (3, 4), (4, 0)],
        16: [(1, 0), (2, 3), (3, 2), (4, 0)],
        17: [(1, 0), (2, 4), (3, 3), (4, 0)],
        18: [(1, 0), (2, 4), (3, 3), (4, 2), (5, 3)],
        19: [(2, 0), (3, 3), (4, 2), (5, 2)],
        20: [(3, 0), (4, 0)],
    }
    for y, row in left_handle.items():
        for x, s in row:
            put(img, x, y, C("straw", s))

    right_handle = {
        11: [(26, 0), (27, 0), (28, 0)],
        12: [(25, 2), (26, 2), (27, 3), (28, 2), (29, 0)],
        13: [(26, 0), (27, 2), (28, 3), (29, 1), (30, 0)],
        14: [(27, 0), (28, 2), (29, 1), (30, 0)],
        15: [(27, 0), (28, 3), (29, 2), (30, 0)],
        16: [(27, 0), (28, 2), (29, 1), (30, 0)],
        17: [(27, 0), (28, 3), (29, 1), (30, 0)],
        18: [(26, 1), (27, 2), (28, 2), (29, 1), (30, 0)],
        19: [(26, 1), (27, 1), (28, 2), (29, 0)],
        20: [(27, 0), (28, 0)],
    }
    for y, row in right_handle.items():
        for x, s in row:
            put(img, x, y, C("straw", s))

    return img


def draw_millstone_cylinder(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    thickness: int,
) -> set[tuple[int, int]]:
    stone_px: set[tuple[int, int]] = set()
    top_px: set[tuple[int, int]] = set()

    for y in range(32):
        for x in range(32):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                top_px.add((x, y))
                stone_px.add((x, y))
            else:
                for t in range(1, thickness + 1):
                    if ((x - cx) / rx) ** 2 + ((y - (cy + t)) / ry) ** 2 <= 1.0:
                        stone_px.add((x, y))
                        break

    for (x, y) in stone_px:
        is_edge = any((x + dx, y + dy) not in stone_px for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, C("ibushi", 0))
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry

        if (x, y) in top_px:
            # Check if on front/top border of the top plane
            is_top_front_rim = (x, y + 1) not in top_px
            is_top_back_rim = (x, y - 1) not in top_px or (x - 1, y) not in top_px
            if is_top_back_rim and nx < 0.25 and ny < 0.1:
                col = C("ibushi", 7)
            elif is_top_front_rim and nx < 0.35:
                col = C("ibushi", 6)
            elif is_top_front_rim:
                col = C("ibushi", 5)
            else:
                light_val = -0.55 * nx - 0.45 * ny
                if light_val > 0.22:
                    col = C("ibushi", 6)
                elif light_val > -0.18:
                    col = C("ibushi", 5)
                else:
                    col = C("ibushi", 4)
            put(img, x, y, col)
        else:
            # Thick front stone drum wall with vertical chiseled dressing texture
            if nx < -0.55:
                s = 5
            elif nx < -0.15:
                s = 4
            elif nx < 0.25:
                s = 3
            elif nx < 0.62:
                s = 2
            else:
                s = 1
            if x % 3 == 0 and (x, y + 1) in stone_px:
                s = max(1, s - 1)
            put(img, x, y, C("ibushi", s))

    return top_px


def draw_millstone_pair() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Grounded contact shadow beneath & slightly right of the square wooden pallet
    draw.rectangle([3, 29, 29, 30], fill=C("asphalt", 1))
    vline(img, 29, 16, 29, C("asphalt", 1))
    hline(img, 3, 28, 29, C("ink", 0))
    put(img, 2, 29, C("asphalt", 1))

    # 2. Square wooden pallet in strict 3/4 orthogonal RPG perspective (x=2..28, y=14..29)
    draw.rectangle([2, 14, 28, 26], outline=C("wood", 0), fill=C("wood", 4))

    # Slatted pallet top deck planks (y=15..25)
    slat_gaps = {17, 20, 23}
    for y in range(15, 26):
        for x in range(3, 28):
            if y in slat_gaps:
                put(img, x, y, C("wood", 1) if x < 18 else C("wood", 0))
            else:
                if x < 9 and y in (15, 18, 21, 24):
                    s = 6
                elif x < 15:
                    s = 5
                elif x < 22:
                    s = 4
                else:
                    s = 3
                if (x + y * 3) % 7 == 0:
                    s = max(2, s - 1)
                put(img, x, y, C("wood", s))

    # Pallet deck nail heads on left & right stringers
    for ny in (16, 19, 22, 25):
        put(img, 4, ny, C("wood", 2))
        put(img, 26, ny, C("wood", 1))

    # Front thickness of top deck plank (y=26) & three stout skid blocks (y=27..29)
    for x in range(3, 28):
        s = 5 if x < 10 else (4 if x < 20 else 3)
        put(img, x, 26, C("wood", s))

    skids = [(2, 6, 5, 4, 3), (13, 17, 4, 3, 2), (24, 28, 3, 2, 1)]
    # Dark fork openings between skids
    for gx1, gx2 in ((7, 12), (18, 23)):
        hline(img, gx1, gx2, 27, C("wood", 0))
        hline(img, gx1, gx2, 28, C("wood", 1))
        hline(img, gx1, gx2, 29, C("ink", 0))

    for sx1, sx2, s_left, s_mid, s_right in skids:
        draw.rectangle([sx1, 27, sx2, 29], outline=C("wood", 0))
        for y in (27, 28):
            put(img, sx1 + 1, y, C("wood", s_left))
            put(img, sx1 + 2, y, C("wood", s_mid))
            put(img, sx1 + 3, y, C("wood", s_right))

    # Cast shadow of the millstones onto the wooden pallet deck
    for y in range(15, 26):
        for x in range(3, 28):
            in_low_sh = ((x - 18.2) / 9.8) ** 2 + ((y - 20.2) / 5.6) ** 2 <= 1.0
            in_up_sh = ((x - 13.8) / 9.6) ** 2 + ((y - 16.5) / 5.6) ** 2 <= 1.0
            if in_low_sh or in_up_sh:
                put(img, x, y, C("wood", 0) if y in slat_gaps else C("wood", 1))

    # 3. Lower thick gray millstone (shifted slightly bottom-right on pallet)
    low_top = draw_millstone_cylinder(img, cx=17.5, cy=15.5, rx=9.2, ry=5.4, thickness=4)
    # Grinding dress furrows on exposed right crescent of lower stone
    for fx, fy in ((22, 13), (23, 13), (23, 15), (24, 15), (22, 17), (23, 18), (20, 19)):
        if (fx, fy) in low_top:
            put(img, fx, fy, C("ibushi", 3))

    # Cast shadow of upper offset stone across lower stone's top & side
    for y in range(10, 24):
        for x in range(8, 26):
            if ((x - 14.3) / 9.5) ** 2 + ((y - 13.2) / 6.8) ** 2 <= 1.0:
                cur = img.getpixel((x, y))
                if cur[3] == 255 and cur != C("ibushi", 0):
                    put(img, x, y, C("ibushi", 1) if x < 21 else C("ibushi", 2))

    # 4. Upper thick gray millstone (offset up-left)
    up_top = draw_millstone_cylinder(img, cx=13.0, cy=10.5, rx=9.2, ry=5.4, thickness=4)

    # Radial/tangential grinding furrows carved into upper stone's flat top face
    furrows_dark = [
        (7, 9), (8, 9),
        (10, 7), (11, 6),
        (15, 6), (16, 7),
        (6, 11), (7, 12), (8, 12),
        (10, 14), (11, 14),
        (15, 14), (16, 14),
        (18, 12), (19, 12),
        (18, 10), (19, 10),
    ]
    furrows_light = [(8, 8), (11, 7), (7, 11), (11, 13), (15, 13), (18, 11)]
    for fx, fy in furrows_dark:
        if (fx, fy) in up_top:
            put(img, fx, fy, C("ibushi", 3) if fx > 12 else C("ibushi", 4))
    for fx, fy in furrows_light:
        if (fx, fy) in up_top:
            put(img, fx, fy, C("ibushi", 7) if fx < 12 else C("ibushi", 6))

    # 5. Deep central feed hole (at center of upper stone cx=13, cy=10.5)
    # Catch-light bevel along bottom-right edge of hole
    for hx, hy in ((11, 12), (12, 13), (13, 13), (14, 13), (15, 12), (16, 11)):
        put(img, hx, hy, C("ibushi", 6))
    # Upper rim outline
    hline(img, 11, 15, 9, C("ibushi", 0))
    put(img, 10, 10, C("ibushi", 0))
    put(img, 16, 10, C("ibushi", 0))
    # Inner vertical stone bore visible on back wall in 3/4 view
    put(img, 11, 10, C("ibushi", 1))
    put(img, 12, 10, C("ibushi", 2))
    put(img, 13, 10, C("ibushi", 2))
    put(img, 14, 10, C("ibushi", 1))
    put(img, 15, 10, C("ibushi", 1))
    # Deep central dark shaft abyss
    hline(img, 10, 15, 11, C("ibushi", 0))
    hline(img, 11, 14, 12, C("ibushi", 0))

    # 6. Stout upright crank mounted near the top-right rim of the upper millstone
    # Small shadow cast onto stone rim by crank base
    put(img, 20, 8, C("ibushi", 2))
    put(img, 21, 8, C("ibushi", 2))
    put(img, 20, 9, C("ibushi", 2))

    # Iron crank socket & short arm plate anchored near top rim (x=15..19, y=7..8)
    hline(img, 15, 19, 7, C("steel", 0))
    put(img, 15, 8, C("steel", 0))
    put(img, 16, 8, C("steel", 5))
    put(img, 17, 8, C("steel", 4))
    put(img, 18, 8, C("steel", 2))
    put(img, 19, 8, C("steel", 0))
    hline(img, 16, 19, 9, C("steel", 0))

    # Stout upright wooden turning handle (x=16..19, y=1..7)
    hline(img, 17, 18, 1, C("cedar", 0))
    # 3/4 knob top plane
    put(img, 16, 2, C("cedar", 0))
    put(img, 17, 2, C("cedar", 6))
    put(img, 18, 2, C("cedar", 5))
    put(img, 19, 2, C("cedar", 0))
    # Stout vertical handle grip
    for y in range(3, 8):
        put(img, 16, y, C("cedar", 0))
        put(img, 17, y, C("cedar", 4 if y == 3 else 5))
        put(img, 18, y, C("cedar", 2 if y == 3 else 3))
        put(img, 19, y, C("cedar", 0))

    return img


def draw_cabbage_head(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    phase: float,
    vein_flip: int = 1,
) -> None:
    head_px: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            # Subtle 5-lobed ruffled cabbage rosette contour
            r_lim = 1.0 + 0.06 * math.cos(5.0 * ang + phase)
            if math.hypot(dx, dy) <= r_lim:
                head_px.add((x, y))

    for (x, y) in head_px:
        is_edge = any((x + dx, y + dy) not in head_px for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, C("midori", 0))
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        d_light = math.hypot(nx + 0.35, ny + 0.38)
        if d_light < 0.38:
            s = 7
        elif d_light < 0.72:
            s = 6
        elif d_light < 1.08:
            s = 5
        elif d_light < 1.42:
            s = 4
        else:
            s = 3
        put(img, x, y, C("midori", s))

    # Crisp overlapping cabbage leaf folds, dark tuck crevices & pale leaf ribs
    icx, icy = int(round(cx)), int(round(cy))
    folds_dark = [
        (icx - 1 * vein_flip, icy - 2),
        (icx, icy - 2),
        (icx + 1 * vein_flip, icy - 1),
        (icx - 3 * vein_flip, icy - 1),
        (icx - 2 * vein_flip, icy),
        (icx - 1 * vein_flip, icy + 1),
        (icx + 2 * vein_flip, icy + 1),
        (icx + 1 * vein_flip, icy + 2),
        (icx, icy + 2),
        (icx - 3 * vein_flip, icy + 2),
    ]
    folds_bright = [
        (icx - 1 * vein_flip, icy - 1),
        (icx, icy - 1),
        (icx - 2 * vein_flip, icy - 1),
        (icx - 1 * vein_flip, icy),
        (icx, icy + 1),
        (icx + 2 * vein_flip, icy),
        (icx + 1 * vein_flip, icy + 1),
        (icx - 2 * vein_flip, icy + 2),
        (icx - 1 * vein_flip, icy + 3),
        (icx + 1 * vein_flip, icy + 3),
    ]
    for fx, fy in folds_dark:
        if (fx, fy) in head_px and all((fx + dx, fy + dy) in head_px for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, fx, fy, C("midori", 2 if fy < icy + 1 else 1))
    for fx, fy in folds_bright:
        if (fx, fy) in head_px and all((fx + dx, fy + dy) in head_px for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, fx, fy, C("midori", 7 if fx <= icx else 6))


def draw_cabbage_crate() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Grounded contact shadow under & right of the crate
    hline(img, 4, 29, 29, C("ink", 0))
    hline(img, 5, 28, 30, C("asphalt", 1))
    put(img, 3, 29, C("asphalt", 1))
    vline(img, 29, 26, 28, C("asphalt", 1))

    # 2. Open crate back board, 3/4 side wall top rails & dark interior cavity (x=3..28, y=8..18)
    draw.rectangle([3, 8, 28, 18], outline=C("wood", 0), fill=C("wood", 0))
    hline(img, 5, 26, 9, C("wood", 4))
    hline(img, 5, 26, 10, C("wood", 2))
    # Lit top thickness of left & right side crate walls
    for y in range(9, 17):
        put(img, 4, y, C("wood", 5 if y < 13 else 6))
        put(img, 5, y, C("wood", 0))
        put(img, 26, y, C("wood", 0))
        put(img, 27, y, C("wood", 4 if y < 13 else 3))

    # 3. Back-left and back-right pale green cabbage heads crowding the open crate
    draw_cabbage_head(img, cx=9.8, cy=9.6, rx=6.2, ry=5.6, phase=0.3, vein_flip=1)
    draw_cabbage_head(img, cx=21.4, cy=9.8, rx=6.0, ry=5.5, phase=1.4, vein_flip=-1)

    # 4. Open slatted crate front face (drawn before front cabbage's spilling leaves!)
    # Slatted gap (y=22..23) letting pale green cabbage belly peek through between front boards
    for y in (22, 23):
        for x in range(7, 25):
            s = 3 if (10 <= x <= 16 and y == 22) else (2 if x < 19 else 1)
            put(img, x, y, C("midori", s))

    # Low upper front board (x=7..24, y=17..21)
    hline(img, 7, 24, 17, C("wood", 0))
    for x in range(7, 25):
        put(img, x, 18, C("wood", 5 if x < 16 else 4))
        put(img, x, 19, C("wood", 4 if x < 15 else 3))
        put(img, x, 20, C("wood", 4 if (x < 13 and x % 4 != 0) else (3 if x < 20 else 2)))
    hline(img, 7, 24, 21, C("wood", 0))

    # Lower front board (x=7..24, y=24..28)
    hline(img, 7, 24, 24, C("wood", 0))
    for x in range(7, 25):
        put(img, x, 25, C("wood", 5 if x < 16 else 4))
        put(img, x, 26, C("wood", 4 if (x < 15 and x % 5 != 0) else 3))
        put(img, x, 27, C("wood", 3 if x < 16 else 2))
    hline(img, 7, 24, 28, C("wood", 0))

    # Front left corner post (x=3..6, y=16..28) & front right corner post (x=25..28, y=16..28)
    draw.rectangle([3, 16, 6, 28], outline=C("wood", 0))
    put(img, 4, 17, C("wood", 6))
    put(img, 5, 17, C("wood", 6))
    for y in range(18, 28):
        put(img, 4, y, C("wood", 5))
        put(img, 5, y, C("wood", 4 if y < 24 else 3))
    put(img, 4, 19, C("steel", 4))
    put(img, 4, 26, C("steel", 4))

    draw.rectangle([25, 16, 28, 28], outline=C("wood", 0))
    put(img, 26, 17, C("wood", 5))
    put(img, 27, 17, C("wood", 4))
    for y in range(18, 28):
        put(img, 26, y, C("wood", 3))
        put(img, 27, y, C("wood", 2))
    put(img, 27, 19, C("steel", 2))
    put(img, 27, 26, C("steel", 2))

    # 5. Front-center pale green cabbage head nestled forward between the back two
    draw_cabbage_head(img, cx=15.5, cy=13.5, rx=6.3, ry=5.2, phase=2.2, vein_flip=1)

    # 6. Broad curled outer cabbage leaves spilling over the low front board (y=15..23)
    # Cast shadows from overhanging leaves onto the front wooden board
    for sx, sy in (
        (7, 20), (8, 20), (9, 20), (10, 21),
        (11, 23), (12, 23), (13, 23), (14, 23), (15, 23), (16, 22),
        (18, 21), (19, 21), (20, 21), (21, 20), (22, 20),
    ):
        if sy in (22, 23):
            put(img, sx, sy, C("midori", 0))
        else:
            put(img, sx, sy, C("wood", 1))

    # Left flanking curled leaf draping over left side of low front board (x=6..10, y=15..19)
    left_leaf = {
        15: [(6, 0), (7, 5), (8, 5), (9, 4)],
        16: [(5, 0), (6, 6), (7, 5), (8, 4), (9, 3)],
        17: [(5, 0), (6, 6), (7, 7), (8, 5), (9, 4), (10, 0)],
        18: [(6, 0), (7, 6), (8, 6), (9, 5), (10, 0)],
        19: [(7, 0), (8, 0), (9, 0)],
    }
    for y, row in left_leaf.items():
        for x, s in row:
            put(img, x, y, C("midori", s))

    # Center-right broad curled leaf spilling over right-center of low front board (x=16..22, y=16..20)
    right_leaf = {
        16: [(17, 3), (18, 4), (19, 5), (20, 4), (21, 3), (22, 0)],
        17: [(17, 2), (18, 4), (19, 6), (20, 5), (21, 4), (22, 3), (23, 0)],
        18: [(17, 2), (18, 5), (19, 5), (20, 6), (21, 4), (22, 3), (23, 0)],
        19: [(17, 0), (18, 6), (19, 6), (20, 5), (21, 5), (22, 0)],
        20: [(18, 0), (19, 0), (20, 0), (21, 0)],
    }
    for y, row in right_leaf.items():
        for x, s in row:
            put(img, x, y, C("midori", s))

    # Broad hero center-left curled leaf spilling furthest down over low front board (x=9..17, y=16..22)
    center_leaf = {
        16: [(10, 4), (11, 5), (12, 5), (13, 7), (14, 5), (15, 4), (16, 3)],
        17: [(9, 0), (10, 5), (11, 5), (12, 6), (13, 7), (14, 5), (15, 4), (16, 3), (17, 0)],
        18: [(9, 0), (10, 5), (11, 6), (12, 5), (13, 7), (14, 6), (15, 5), (16, 4), (17, 0)],
        19: [(9, 0), (10, 6), (11, 5), (12, 6), (13, 5), (14, 7), (15, 5), (16, 4), (17, 0)],
        20: [(10, 0), (11, 7), (12, 6), (13, 6), (14, 5), (15, 6), (16, 0)],
        21: [(11, 0), (12, 7), (13, 7), (14, 6), (15, 0)],
        22: [(12, 0), (13, 0), (14, 0)],
    }
    for y, row in center_leaf.items():
        for x, s in row:
            put(img, x, y, C("midori", s))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wicker-demijohn": draw_wicker_demijohn(),
        "fa-millstone-pair": draw_millstone_pair(),
        "fa-cabbage-crate": draw_cabbage_crate(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()