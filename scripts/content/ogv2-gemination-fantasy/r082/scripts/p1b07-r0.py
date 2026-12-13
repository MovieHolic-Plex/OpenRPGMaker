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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def draw_horseshoe_copy_desk() -> Image.Image:
    """48x32: Horseshoe-shaped oak desktop curving around an open front,
    cream writing surface on one arm and deep blue ink bowl sunk into the other."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow (under inner curved bay and both front arm pedestals)
    hline(img, 19, 28, 21, ink[0])
    hline(img, 18, 29, 22, asphalt[0])
    hline(img, 16, 18, 23, ink[0])
    hline(img, 29, 31, 23, ink[0])
    put(img, 15, 25, ink[0])
    put(img, 32, 25, ink[0])

    # Left & right pedestal ground shadows
    hline(img, 3, 14, 30, ink[0])
    put(img, 2, 29, asphalt[0])
    put(img, 15, 29, asphalt[0])
    hline(img, 33, 44, 30, ink[0])
    put(img, 32, 29, asphalt[0])
    put(img, 45, 29, asphalt[0])

    # 2. Inner horseshoe bay recessed vertical oak apron / paneling (x = 16..31)
    # y_inner_top(x) is the bottom pixel of the desktop top plane along the bay opening
    inner_top_y: dict[int, int] = {}
    for x in range(20, 28):
        inner_top_y[x] = 8
    for x in (18, 19, 28, 29):
        inner_top_y[x] = 9
    for x in (17, 30):
        inner_top_y[x] = 10
    for x in (16, 31):
        inner_top_y[x] = 11

    for x in range(16, 32):
        yt = inner_top_y[x]
        # 2px overhanging molded bullnose rim of desktop inside bay
        rim_col = wood[4] if x >= 25 else (wood[3] if x >= 20 else wood[2])
        put(img, x, yt + 1, rim_col)
        put(img, x, yt + 2, wood[0])

        # 10px tall curved oak modesty wall underneath desktop rim
        wall_y0 = yt + 3
        wall_y1 = yt + 12
        # Concave lighting: left side of bay faces right (away from top-left light),
        # right side of bay faces left (catches top-left light)
        if x <= 18:
            base_idx = 1
        elif x <= 23:
            base_idx = 2
        elif x <= 27:
            base_idx = 3
        else:
            base_idx = 4

        is_seam = x in (19, 23, 27)
        for y in range(wall_y0, wall_y1):
            if y == wall_y0:
                put(img, x, y, wood[1])  # deep shadow under desktop overhang
            elif y == wall_y0 + 1:
                put(img, x, y, wood[max(1, base_idx - 1)])
            elif y == wall_y1 - 2:
                # Baseboard rail highlight
                put(img, x, y, wood[min(5, base_idx + 1)] if not is_seam else wood[1])
            elif y == wall_y1 - 1:
                put(img, x, y, wood[max(1, base_idx - 1)])
            else:
                if is_seam:
                    put(img, x, y, wood[max(1, base_idx - 1)])
                elif (y + x) % 5 == 0:
                    put(img, x, y, wood[min(5, base_idx + 1)])
                else:
                    put(img, x, y, wood[base_idx])
        put(img, x, wall_y1, wood[0])  # bottom outline of inner curved oak panel

    # 3. Left Arm & Right Arm Front Oak Pedestals (y = 16..29)
    def draw_pedestal(x_left: int, is_left_arm: bool) -> None:
        # x_left = 2 for left arm (x=2..15), x_left = 32 for right arm (x=32..45)
        x_right = x_left + 13
        # Side vertical edges from outer corner curve down to base
        vline(img, x_left, 15, 28, wood[0])
        vline(img, x_right, 15, 28, wood[0])

        # Molded desktop front bullnose overhang (2px tall)
        for x in range(x_left + 1, x_right):
            is_corner = x in (x_left + 1, x_right - 1)
            y_rim = 17 if is_corner else 18
            if is_left_arm:
                lip_c = cedar[4] if x < x_left + 8 else wood[5]
            else:
                lip_c = wood[5] if x < x_left + 7 else wood[3]
            put(img, x, y_rim, lip_c)
            put(img, x, y_rim + 1, wood[0])

        # Pedestal body (x_left+1 .. x_right-1, y = 19..29)
        for x in range(x_left + 1, x_right):
            is_corner = x in (x_left + 1, x_right - 1)
            y_start = 19 if is_corner else 20
            # Feet at outer/inner stiles (3px wide each), arched kickspace in middle (6px wide)
            in_kickspace = (x_left + 4) <= x <= (x_right - 4)
            y_bot = 28 if in_kickspace else 29

            for y in range(y_start, y_bot):
                if y == y_start:
                    put(img, x, y, wood[1])  # overhang drop shadow
                    continue
                # Base tone shifted slightly darker on right arm / right edge
                if is_left_arm:
                    c_idx = 4 if x <= x_left + 8 else 3
                else:
                    c_idx = 3 if x <= x_left + 8 else 2
                if x == x_left + 1:
                    c_idx = min(5, c_idx + 1)  # left stile highlight
                if x == x_right - 1:
                    c_idx = max(1, c_idx - 1)  # right stile shade
                put(img, x, y, wood[c_idx])

            put(img, x, y_bot, wood[0])
            if in_kickspace:
                put(img, x, 29, ink[0])  # dark recess under kickplate arch

        # Recessed framed cabinet/drawer panel on pedestal front
        px0, px1 = x_left + 3, x_right - 3
        py0, py1 = 21, 26
        hline(img, px0, px1, py0, wood[2] if not is_left_arm else wood[3])
        vline(img, px0, py0, py1, wood[2])
        hline(img, px0 + 1, px1, py1, wood[5] if is_left_arm else wood[4])
        vline(img, px1, py0 + 1, py1, wood[4] if is_left_arm else wood[3])

        # Inner recessed panel face + subtle wood grain
        inner_fill = wood[4] if is_left_arm else wood[3]
        inner_grain = wood[3] if is_left_arm else wood[2]
        rect(img, px0 + 1, py0 + 1, px1 - 1, py1 - 1, inner_fill)
        hline(img, px0 + 1, px1 - 1, py0 + 3, inner_grain)

        # Small brass drawer/cabinet pull knob centered in panel
        kx = x_left + 6
        put(img, kx, 23, yellow[5])
        put(img, kx + 1, 23, yellow[3])
        put(img, kx, 24, wood[1])
        put(img, kx + 1, 24, wood[1])

    draw_pedestal(2, True)
    draw_pedestal(32, False)

    # 4. Horseshoe Oak Desktop Top Plane Mask
    outer_spans: dict[int, tuple[int, int]] = {
        1: (14, 33),
        2: (10, 37),
        3: (7, 40),
        4: (5, 42),
        5: (4, 43),
        6: (3, 44),
    }
    for y in range(7, 16):
        outer_spans[y] = (2, 45)

    top_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in outer_spans.items():
        for x in range(x0, x1 + 1):
            # Subtract inner U bay opening
            if y == 9 and 20 <= x <= 27:
                continue
            if y == 10 and 18 <= x <= 29:
                continue
            if y == 11 and 17 <= x <= 30:
                continue
            if y >= 12 and 16 <= x <= 31:
                continue
            top_mask.add((x, y))

    # Rounded front ends of left and right desktop arms (y = 16, 17)
    for x in range(3, 15):
        top_mask.add((x, 16))
    for x in range(4, 14):
        top_mask.add((x, 17))
    for x in range(33, 45):
        top_mask.add((x, 16))
    for x in range(34, 44):
        top_mask.add((x, 17))

    # Helper to detect perimeter of desktop top mask
    def is_top_edge(x: int, y: int) -> bool:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in top_mask:
                return True
        return False

    # Fill oak desktop top surface with top-left directional gradient, plank grain & bevels
    for (x, y) in sorted(top_mask):
        if is_top_edge(x, y):
            put(img, x, y, wood[0])
            continue

        # Directional lighting value across desktop (higher toward top-left)
        light_score = (48 - x) * 0.55 + (20 - y) * 1.15
        if light_score > 36:
            col = cedar[5]
        elif light_score > 27:
            col = wood[6]
        elif light_score > 18:
            col = wood[5]
        else:
            col = wood[4]

        # Subtle oak wood grain lines following the horseshoe plank joins
        if y in (4, 7, 11, 14) and (x + y * 3) % 6 in (0, 1):
            col = wood[4] if col in (wood[5], wood[6], cedar[5]) else wood[3]
        elif y in (3, 9) and (x + y) % 7 == 0 and x < 30:
            col = cedar[6] if x < 18 else cedar[5]

        # 1px inner bevel highlight just inside top-left outer border and right-bay inner border
        if (x - 1, y) not in top_mask or (x, y - 1) not in top_mask:
            if (x - 1, y) in ((x - 1, y),) and x < 36 and y < 14:
                col = cedar[6] if x < 22 and y < 8 else cedar[5]
        elif (x + 1, y) not in top_mask or (x, y + 1) not in top_mask:
            # Subtle warm shadow bevel along bottom/right edges of desktop top
            if x > 28 or y >= 15:
                col = wood[3] if x > 38 else wood[4]

        put(img, x, y, col)

    # Subtle carved pen-groove along center back arch (x = 19..28, y = 4..5)
    hline(img, 20, 27, 4, wood[2])
    put(img, 19, 4, wood[3])
    put(img, 28, 4, wood[3])
    hline(img, 20, 27, 5, cedar[5])

    # 5. Cream Writing Surface inlaid on Left Arm (x = 4..12, y = 7..15)
    # Outer inlaid recess frame
    for x in range(4, 13):
        for y in range(7, 16):
            if (x in (4, 12)) and (y in (7, 15)):
                continue  # clipped corners follow curved arm nicely
            if x == 4 or y == 7:
                put(img, x, y, cream[0])
            elif x == 12 or y == 15:
                put(img, x, y, cream[1])
            else:
                # Crisp cream parchment writing surface with top-left lighting
                if x + y <= 15:
                    put(img, x, y, cream[6])
                elif x + y <= 20:
                    put(img, x, y, cream[5])
                else:
                    put(img, x, y, cream[4])

    # Corner border pixels where clipped corners meet
    for cx, cy in ((5, 8), (11, 8), (5, 14), (11, 14)):
        put(img, cx, cy, yellow[4] if cx == 5 and cy == 8 else cream[2])

    # Neat manuscript text / ruled writing lines on cream pad
    for rx in (6, 7, 9, 10):
        put(img, rx, 9, cream[2] if rx % 2 == 0 else cream[3])
    for rx in (6, 8, 9, 10):
        put(img, rx, 11, cream[2] if rx != 9 else cream[3])
    for rx in (6, 7, 8):
        put(img, rx, 13, cream[3])

    # 6. Deep Blue Ink Bowl Sunk Into Right Arm (center ~ (39, 11), x = 35..43, y = 7..15)
    cx, cy = 39.0, 11.0
    for y in range(7, 16):
        for x in range(35, 44):
            dx = x - cx
            dy = (y - cy) * 1.08  # slight foreshortening in 3/4 view
            dist = math.hypot(dx, dy)
            if 3.45 <= dist <= 4.35:
                # Sunken wooden socket bevel: top-left inner wall shaded, bottom-right lip lit!
                if dx + dy < -0.3:
                    put(img, x, y, wood[1])
                elif dx + dy < 0.8:
                    put(img, x, y, wood[3])
                else:
                    put(img, x, y, cedar[5])
            elif 2.65 < dist < 3.45:
                # Ceramic/metal inkwell rim outline
                put(img, x, y, navy[0] if dx + dy <= 0.5 else blue[0])
            elif dist <= 2.65:
                # Deep liquid blue ink inside the sunken bowl
                if dx + dy < -1.1:
                    put(img, x, y, blue[0])  # overhang shadow inside bowl
                elif dx + dy < 0.3:
                    put(img, x, y, blue[1])
                elif dx + dy < 1.8:
                    put(img, x, y, blue[2])
                else:
                    put(img, x, y, blue[3])  # deep liquid bounce glow at bottom-right

    # Crisp specular liquid highlight glint on the ink surface
    put(img, 38, 10, blue[5])
    put(img, 39, 10, blue[4])
    put(img, 38, 11, blue[3])

    return img


def draw_patchwork_book_sling() -> Image.Image:
    """32x32: A square atlas rests inside an open patchwork sling on the floor,
    with two loop handles splayed sideways and its red spine exposed at the front."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    cha = PAL["cha"]
    midori = PAL["midori"]
    kinari = PAL["kinari"]
    kawara = PAL["kawara"]
    straw = PAL["straw"]
    tile = PAL["tile"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    green = PAL["green"]

    # 1. Soft opaque contact shadows under sling base and sideways loop handles
    hline(img, 8, 23, 26, ink[0])
    hline(img, 10, 21, 27, asphalt[0])
    put(img, 7, 25, ink[0])
    put(img, 24, 25, ink[0])
    put(img, 6, 24, asphalt[0])
    put(img, 25, 24, asphalt[0])

    # Shadows under left and right splayed loop handles
    hline(img, 2, 5, 21, ink[0])
    put(img, 1, 20, asphalt[0])
    hline(img, 26, 29, 21, ink[0])
    put(img, 30, 20, asphalt[0])

    # 2. Two Loop Handles Splayed Sideways (Left: x=1..6, Right: x=25..30, y=11..20)
    # Left loop handle with open transparent hole at x=4..5, y=15..17
    hline(img, 3, 6, 11, cha[0])
    put(img, 2, 12, cha[0])
    hline(img, 3, 6, 12, cha[6])
    put(img, 1, 13, cha[0])
    put(img, 2, 13, cha[6])
    hline(img, 3, 5, 13, cha[5])
    put(img, 6, 13, cha[4])

    put(img, 1, 14, cha[0])
    put(img, 2, 14, cha[5])
    put(img, 3, 14, cha[4])
    hline(img, 4, 5, 14, cha[0])  # inner upper strap outline

    for y in (15, 16, 17):
        put(img, 1, y, cha[0])
        put(img, 2, y, cha[5] if y < 17 else cha[4])
        put(img, 3, y, cha[0])  # inner left outline around transparent loop hole
        # x = 4, 5 remain transparent (alpha 0), except 1px contact shadow at y=15
        if y == 15:
            put(img, 4, 15, asphalt[0])
            put(img, 5, 15, asphalt[0])

    put(img, 1, 18, cha[0])
    put(img, 2, 18, cha[4])
    put(img, 3, 18, cha[3])
    hline(img, 4, 5, 18, cha[0])  # inner lower strap top outline

    put(img, 1, 19, cha[0])
    hline(img, 2, 5, 19, cha[4])
    put(img, 6, 19, cha[3])
    put(img, 2, 20, cha[0])
    hline(img, 3, 5, 20, cha[2])  # 3D strap thickness
    hline(img, 3, 5, 20, cha[0])
    # Refine y=19..20 so lower strap has 1px lit top, 1px shaded front edge, 1px outline:
    hline(img, 3, 5, 19, cha[4])
    put(img, 2, 19, cha[3])
    hline(img, 3, 5, 20, cha[2])
    put(img, 2, 20, cha[0])
    hline(img, 3, 5, 21, cha[0])
    hline(img, 2, 5, 22, asphalt[0])

    # Right loop handle (x = 25..30, open transparent hole at x = 26..27, y = 15..17)
    hline(img, 25, 28, 11, cha[0])
    hline(img, 25, 28, 12, cha[5])
    put(img, 29, 12, cha[0])
    put(img, 25, 13, cha[3])
    hline(img, 26, 28, 13, cha[4])
    put(img, 29, 13, cha[3])
    put(img, 30, 13, cha[0])

    hline(img, 26, 27, 14, cha[0])  # inner upper strap outline
    put(img, 28, 14, cha[4])
    put(img, 29, 14, cha[3])
    put(img, 30, 14, cha[0])

    for y in (15, 16, 17):
        if y == 15:
            put(img, 26, 15, asphalt[0])
            put(img, 27, 15, asphalt[0])
        put(img, 28, y, cha[0])  # inner right outline around transparent loop hole
        put(img, 29, y, cha[3] if y < 17 else cha[2])
        put(img, 30, y, cha[0])

    hline(img, 26, 27, 18, cha[0])  # inner lower strap top outline
    put(img, 28, 18, cha[3])
    put(img, 29, 18, cha[2])
    put(img, 30, 18, cha[0])

    put(img, 25, 19, cha[2])
    hline(img, 26, 28, 19, cha[3])
    put(img, 29, 19, cha[2])
    put(img, 30, 19, cha[0])

    hline(img, 26, 28, 20, cha[1])  # 3D strap front thickness
    put(img, 29, 20, cha[0])
    hline(img, 26, 28, 21, cha[0])
    hline(img, 26, 29, 22, asphalt[0])

    # 3. Open Patchwork Sling Cradle Body (x = 6..25, y = 3..25)
    sling_spans: dict[int, tuple[int, int]] = {
        3: (9, 22),
        4: (7, 24),
        5: (6, 25),
    }
    for y in range(6, 23):
        sling_spans[y] = (6, 25)
    sling_spans[23] = (6, 25)
    sling_spans[24] = (7, 24)
    sling_spans[25] = (8, 23)

    sling_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in sling_spans.items():
        for x in range(x0, x1 + 1):
            sling_mask.add((x, y))

    def patch_ramp(x: int, y: int) -> list[tuple[int, int, int, int]]:
        # Distinct woven patchwork squares across the open sling
        if y <= 10:
            if x <= 12:
                return midori
            elif x <= 18:
                return kinari
            else:
                return kawara
        elif y <= 17:
            if x <= 15:
                return straw
            else:
                return cedar
        else:
            if x <= 12:
                return tile
            elif x <= 19:
                return straw
            else:
                return midori

    def is_sling_border(x: int, y: int) -> bool:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in sling_mask:
                return True
        return False

    for (x, y) in sorted(sling_mask):
        ramp = patch_ramp(x, y)
        if is_sling_border(x, y):
            put(img, x, y, ramp[0])
            continue

        # Quilted front thickness at bottom of side flaps & under-book cloth edge (y >= 22)
        if y >= 23:
            put(img, x, y, ramp[1] if x > 16 or y == 24 else ramp[2])
            continue

        # Soft folded bolster lighting on top/left vs right/inner recess
        hi = min(len(ramp) - 1, 5)
        mid_hi = min(len(ramp) - 1, 4)
        mid = min(len(ramp) - 1, 3)
        lo = 2

        if y <= 5 or (x <= 8 and y <= 14):
            c = ramp[hi] if (x + y) < 20 else ramp[mid_hi]
        elif x >= 23:
            c = ramp[mid] if y < 15 else ramp[lo]
        else:
            c = ramp[mid_hi] if x < 16 else ramp[mid]

        # Quilted stitch seams between patchwork panels
        if y in (10, 17) or (y <= 10 and x in (12, 18)) or (y >= 18 and x in (12, 19)):
            c = ramp[1]
        put(img, x, y, c)

    # Visible running-stitch thread accents across patchwork seams
    for sx in (8, 10, 21, 23):
        put(img, sx, 10, kinari[4])
    for sx in (7, 9, 22, 24):
        put(img, sx, 17, kinari[4])
    for sy in (5, 7):
        put(img, 12, sy, kinari[4])
        put(img, 18, sy, kinari[4])

    # Deep cloth fold crease shadow right around the nestled book (x = 9..22, y = 6..23)
    hline(img, 10, 21, 6, midori[1])
    for x in range(13, 19):
        put(img, x, 6, kinari[1])
    for x in range(19, 22):
        put(img, x, 6, kawara[1])
    for y in range(8, 22):
        r_left = patch_ramp(9, y)
        r_right = patch_ramp(22, y)
        put(img, 9, y, r_left[1])
        put(img, 22, y, r_right[1])

    # 4. Square Atlas Resting Inside the Sling (x = 10..21, top y = 7..14, front red spine y = 15..22)
    # Top cover board (12x8 foreshortened square in 3/4 view)
    hline(img, 10, 21, 7, wood[0])
    vline(img, 10, 7, 14, wood[0])
    vline(img, 21, 7, 14, wood[0])

    for y in range(8, 14):
        for x in range(11, 21):
            if x == 11 or y == 8:
                put(img, x, y, cream[5] if x < 18 else cream[4])
            elif x == 20 or y == 13:
                put(img, x, y, cream[2])
            else:
                put(img, x, y, cream[4] if x + y < 26 else cream[3])

    # Brass corner bosses on top cover
    put(img, 11, 8, yellow[5])
    put(img, 20, 8, yellow[3])

    # Circular World-Globe / Compass Atlas Medallion centered on cover (x = 13..18, y = 9..12)
    hline(img, 14, 17, 9, yellow[3])
    hline(img, 14, 17, 12, wood[3])
    put(img, 13, 10, yellow[4])
    put(img, 13, 11, yellow[3])
    put(img, 18, 10, wood[3])
    put(img, 18, 11, wood[3])
    # Globe ocean & continents
    put(img, 14, 10, blue[3])
    put(img, 15, 10, green[4])
    put(img, 16, 10, blue[2])
    put(img, 17, 10, green[3])
    put(img, 14, 11, blue[2])
    put(img, 15, 11, blue[2])
    put(img, 16, 11, green[3])
    put(img, 17, 11, blue[1])

    # Quarter-bound red spine wrapping onto front edge of top cover (y = 14) & front face (y = 15..22)
    hline(img, 11, 20, 14, red[2])
    put(img, 10, 14, red[0])
    put(img, 21, 14, red[0])

    # Exposed Red Spine at the front (x = 10..21, y = 15..22, 8px tall rounded crimson spine!)
    vline(img, 10, 15, 22, red[0])
    vline(img, 21, 15, 22, red[0])
    hline(img, 10, 21, 22, red[0])

    for y in range(15, 22):
        for x in range(11, 21):
            # Rounded cylindrical vertical profile + top-left directional shading
            if y == 15:
                c = red[5] if x <= 16 else red[4]
            elif y == 16:
                c = red[4] if x <= 17 else red[3]
            elif y in (17, 18):
                c = red[3] if x <= 17 else red[2]
            elif y in (19, 20):
                c = red[2] if x <= 15 else red[1]
            else:
                c = red[1]
            put(img, x, y, c)

    # Raised spine ribs & gold-stamped bands across the exposed red spine
    for rib_x in (12, 19):
        put(img, rib_x, 15, yellow[5] if rib_x == 12 else yellow[4])
        for y in range(16, 21):
            hi_c = red[5] if y <= 16 else (red[4] if y <= 18 else red[3])
            sh_c = red[2] if y <= 17 else red[1]
            put(img, rib_x, y, hi_c if rib_x == 12 else red[3])
            put(img, rib_x + (1 if rib_x == 12 else -1), y, sh_c if rib_x == 12 else hi_c)
        put(img, rib_x, 21, yellow[3])

    # Gold foil spine title plaque centered on red spine
    put(img, 15, 17, yellow[5])
    put(img, 16, 17, yellow[4])
    put(img, 15, 18, yellow[4])
    put(img, 16, 18, yellow[3])
    hline(img, 15, 16, 19, red[1])

    return img


def draw_moonphase_volume() -> Image.Image:
    """32x16: A thick navy atlas lies flat with a deep crescent notch cut through
    its outer edge, exposing curved layers of cream paper beneath a silver cover."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    navy = PAL["navy"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Front edge y-coordinate of the top plane across x = 3..28:
    # Left navy spine spans x = 2..7; silver cover + outer edge spans x = 8..28
    # with a deep 14px-wide crescent notch cut through x = 11..24!
    y_front_top: dict[int, int] = {}
    for x in range(3, 12):
        y_front_top[x] = 6
    y_front_top[12] = 5
    y_front_top[13] = 4
    y_front_top[14] = 4
    for x in range(15, 21):
        y_front_top[x] = 3
    y_front_top[21] = 4
    y_front_top[22] = 4
    y_front_top[23] = 5
    for x in range(24, 29):
        y_front_top[x] = 6

    # 1. Soft floor contact shadow hugging the thick volume and curving up into the crescent notch
    put(img, 2, 13, asphalt[0])
    put(img, 29, 13, asphalt[0])
    for x in range(3, 29):
        ys = y_front_top[x] + 8  # 1px below the bottom navy board (which ends at +7)
        col = asphalt[0] if x in (3, 12, 23, 28) else ink[0]
        put(img, x, ys, col)

    # 2. Thick Rounded Navy Spine on Left (x = 2..7, y = 1..13)
    # Left outer rounded edge (x = 2)
    vline(img, 2, 3, 12, navy[0])
    put(img, 3, 2, navy[0])
    hline(img, 4, 7, 1, navy[0])

    for x in range(3, 8):
        # Top plane of navy spine (y = 2..6)
        y_start = 3 if x == 3 else 2
        for y in range(y_start, 7):
            if y == 2:
                c = navy[5] if x <= 5 else navy[4]
            elif y == 3:
                c = navy[5] if x == 4 else navy[4]
            elif y in (4, 5):
                c = navy[3]
            else:
                c = navy[2]
            put(img, x, y, c)

        # Front vertical cylindrical face of navy spine (y = 7..12) + bottom outline (y = 13)
        for y in range(7, 13):
            if y in (8, 11):
                # Raised horizontal spine bands with subtle metallic/light highlight
                c = yellow[4] if (x == 5 and y == 8) else (navy[5] if x <= 4 else navy[4])
            elif y == 7:
                c = navy[3] if x <= 5 else navy[2]
            elif y in (9, 10):
                c = navy[2] if x <= 5 else navy[1]
            else:
                c = navy[1]
            put(img, x, y, c)
        put(img, x, 13, navy[0])

    # Quarter-binding joint groove at x = 7 between navy spine and silver cover
    vline(img, 7, 2, 6, navy[1])
    put(img, 7, 2, navy[3])
    vline(img, 7, 7, 12, navy[0])

    # 3. Silver Cover Top Plane, Curved Cream Paper Layers, and Thick Navy Lower Board (x = 8..29)
    for x in range(8, 29):
        yf = y_front_top[x]
        y_back = 2 if x == 28 else 1
        put(img, x, y_back, steel[0])  # back edge outline of silver cover

        # Draw silver cover top surface (y = y_back + 1 .. yf - 1)
        for y in range(y_back + 1, yf):
            # Diagonal top-left metallic sheen across silver cover
            sheen = x - y * 2
            if sheen in (5, 6, 7):
                c = coolwhite[5]
            elif sheen in (3, 4, 8, 9):
                c = coolwhite[4]
            elif x <= 14:
                c = steel[6]
            elif x <= 21:
                c = steel[5]
            else:
                c = steel[4] if y < 5 else steel[3]
            put(img, x, y, c)

        # Crisp front / crescent rim outline of the silver cover at y = yf
        if 12 <= x <= 23:
            # Rim of the deep crescent notch
            rim_c = steel[0] if x <= 17 else steel[1]
        else:
            rim_c = steel[2] if x <= 11 else steel[1]
        put(img, x, yf, rim_c)

        # Exposed 5px-thick block of curved cream paper layers directly beneath silver cover!
        # Concave lighting inside notch (x = 12..23):
        # left inner curve (x = 12..15) faces down-right into overhang shadow;
        # right inner curve (x = 19..23) faces down-left catching top-left light!
        if 12 <= x <= 15:
            p_hi, p_mid, p_lo, p_sh = cream[3], cream[2], cream[1], cream[0]
        elif 16 <= x <= 18:
            p_hi, p_mid, p_lo, p_sh = cream[5], cream[4], cream[2], cream[1]
        elif 19 <= x <= 23:
            p_hi, p_mid, p_lo, p_sh = cream[6], cream[5], cream[3], cream[2]
        elif x <= 11:
            p_hi, p_mid, p_lo, p_sh = cream[5], cream[4], cream[3], cream[1]
        else:
            p_hi, p_mid, p_lo, p_sh = cream[4], cream[3], cream[2], cream[1]

        # 5 distinct curved strata of cream paper following yf + 1 .. yf + 5
        put(img, x, yf + 1, p_sh)   # cast shadow directly beneath overhanging silver cover
        put(img, x, yf + 2, p_hi)   # upper lit cream page layer
        put(img, x, yf + 3, p_lo)   # curved page-layer striation seam
        put(img, x, yf + 4, p_mid)  # lower lit cream page layer
        put(img, x, yf + 5, p_lo)   # bottom page-block seam above navy board

        # Thick 2px Navy Bottom Cover Board (yf + 6 .. yf + 7) framing the base of the volume
        if 12 <= x <= 15:
            nb_c = navy[2]
        elif 19 <= x <= 23 or x <= 11:
            nb_c = navy[4]
        else:
            nb_c = navy[3]
        put(img, x, yf + 6, nb_c)
        put(img, x, yf + 7, navy[0])

    # Right outer corner binding & page edge closure (x = 29, y = 3..12)
    put(img, 29, 3, steel[0])
    put(img, 29, 4, steel[2])
    put(img, 29, 5, steel[0])
    vline(img, 29, 6, 10, cream[0])
    put(img, 29, 11, navy[2])
    put(img, 29, 12, navy[0])

    # Engraved navy moon-phase inlays on left and right wings of the silver cover
    # Left wing waxing moon glyph
    put(img, 9, 3, navy[3])
    put(img, 10, 3, navy[2])
    put(img, 9, 4, navy[3])
    # Right wing waning moon glyph
    put(img, 25, 3, navy[2])
    put(img, 26, 3, navy[3])
    put(img, 26, 4, navy[3])

    # Bright silver highlight glint along the crescent horns
    put(img, 11, 5, coolwhite[5])
    put(img, 24, 5, steel[6])
    put(img, 20, 2, coolwhite[4])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-library-horseshoe-copy-desk", (48, 32), draw_horseshoe_copy_desk()),
        ("fa-library-patchwork-book-sling", (32, 32), draw_patchwork_book_sling()),
        ("fa-library-moonphase-volume", (32, 16), draw_moonphase_volume()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()