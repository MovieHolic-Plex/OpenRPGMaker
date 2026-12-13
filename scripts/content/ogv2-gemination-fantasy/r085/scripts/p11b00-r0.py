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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_flattened_potion_flask() -> Image.Image:
    """32x32 flat round glass potion flask standing upright, wide disc body
    with blue liquid inside, short neck and cork, seen from the front at a 3/4 angle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    glass = PAL["glass"]
    tile = PAL["tile"]
    blue = PAL["blue"]
    white = PAL["white"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow underneath the upright flat-bottomed disc base
    draw.line([(8, 29), (21, 29)], fill=asphalt[0])
    put_px(img, 7, 29, asphalt[1])
    put_px(img, 22, 29, asphalt[1])
    draw.line([(18, 28), (23, 28)], fill=asphalt[0])
    put_px(img, 24, 28, asphalt[1])
    draw.line([(10, 30), (18, 30)], fill=asphalt[1])

    # 2. 3D wide flat-disc glass hull (front circular face + angled 3/4 disc thickness)
    def in_disc_slice(px: float, py: float, cx: float, cy: float, rx: float, ry: float, y_flat: float) -> bool:
        if py > y_flat:
            return False
        return ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0

    cx_f, cy_f, rx_d, ry_d, yf_f = 13.5, 20.8, 9.0, 8.2, 28.0
    dx_d, dy_d = 3.2, -2.5

    in_hull: set[tuple[int, int]] = set()
    in_front: set[tuple[int, int]] = set()
    in_chamber: set[tuple[int, int]] = set()

    for y in range(32):
        for x in range(32):
            if in_disc_slice(x, y, cx_f, cy_f, rx_d, ry_d, yf_f):
                in_front.add((x, y))
                in_hull.add((x, y))
            else:
                for step in range(1, 13):
                    t = step / 12.0
                    if in_disc_slice(
                        x,
                        y,
                        cx_f + dx_d * t,
                        cy_f + dy_d * t,
                        rx_d,
                        ry_d,
                        yf_f + dy_d * t,
                    ):
                        in_hull.add((x, y))
                        break

            # Inner hollow chamber of the front disc face (leaves a crisp 2px glass wall)
            if in_disc_slice(x, y, cx_f, cy_f, 7.0, 6.3, 26.0):
                in_chamber.add((x, y))

    # Add short narrow neck and flared mouth collar to glass mask for unified outer contour
    in_neck_glass: set[tuple[int, int]] = set()
    # Flared glass lip collar (y=5..7)
    for x in range(12, 20):
        in_neck_glass.add((x, 5))
        in_neck_glass.add((x, 7))
    for x in range(11, 21):
        in_neck_glass.add((x, 6))
    # Short pinched cylindrical neck (y=8..11)
    for y in range(8, 12):
        for x in range(13, 19):
            in_neck_glass.add((x, y))

    all_glass = in_hull | in_neck_glass

    # Cork pixels (y=1..5)
    in_cork: set[tuple[int, int]] = set()
    for x in range(14, 18):
        in_cork.add((x, 1))
    for y in range(2, 5):
        for x in range(13, 19):
            in_cork.add((x, y))
    for x in range(14, 18):
        in_cork.add((x, 5))

    # Paint side/top thickness band of the flat disc (3/4 depth plane)
    for (x, y) in in_hull:
        if (x, y) in in_front:
            continue
        # Liquid level inside 3D thickness slopes slightly from y=19 front to y=17 back
        if y >= 18 and x >= 20:
            if y == 18:
                col = blue[3]
            elif y <= 21:
                col = blue[2]
            elif y <= 24:
                col = blue[1]
            else:
                col = blue[0]
        else:
            # Clear curved glass top shoulder and upper-right thickness edge
            if x <= 14:
                col = glass[6] if x <= 11 else glass[5]
            elif x <= 19 and y <= 14:
                col = glass[4]
            elif y <= 16:
                col = glass[3]
            else:
                col = glass[2]
        put_px(img, x, y, col)

    # Paint front circular glass wall & beveled rim
    for (x, y) in in_front:
        if (x, y) in in_chamber:
            continue
        # Check if on the inner front-to-side bevel edge
        is_side_bevel = any(
            (x + nx, y + ny) in (in_hull - in_front)
            for (nx, ny) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_side_bevel:
            if y <= 15 and x <= 16:
                col = glass[6]
            elif y <= 18:
                col = glass[5]
            elif y <= 23:
                col = glass[4]
            else:
                col = glass[3]
        else:
            if y >= 27:
                col = blue[2] if 10 <= x <= 17 else glass[2]
            elif x <= 9 and y <= 20:
                col = glass[5]
            elif x <= 9:
                col = glass[4]
            else:
                col = glass[3]
        put_px(img, x, y, col)

    # Paint interior chamber: upper hollow glass & lower blue potion with 3/4 top meniscus
    meniscus_cy = 19.0
    meniscus_rx = 6.9
    meniscus_ry = 1.65

    for (x, y) in in_chamber:
        in_meniscus = ((x - cx_f) / meniscus_rx) ** 2 + ((y - meniscus_cy) / meniscus_ry) ** 2 <= 1.0
        if in_meniscus:
            # 3/4 elliptical top plane of the blue potion inside the wide disc
            if y >= 20 or (y == 19 and (x <= 8 or x >= 18)):
                col = glass[6] if x <= 15 else blue[5]
            elif y == 19:
                col = blue[5] if x <= 15 else blue[4]
            else:
                col = blue[4] if x <= 15 else blue[3]
        elif y > meniscus_cy:
            # Deep luminous blue potion filling the lower half of the round disc
            light_d = (x - 9.0) * 0.7 + (y - 20.0) * 1.0
            if light_d < 3.2:
                col = blue[4]
            elif light_d < 7.2:
                col = blue[3]
            elif light_d < 10.5:
                col = blue[2]
            else:
                col = blue[1]
        else:
            # Hollow upper chamber seen through front & back glass walls
            if x <= 11 and y <= 16:
                col = glass[4]
            elif x <= 15:
                col = tile[4]
            elif x <= 18:
                col = tile[3]
            else:
                col = tile[2]
        put_px(img, x, y, col)

    # Potion bubbles inside the blue liquid
    put_px(img, 11, 22, glass[6])
    put_px(img, 14, 24, blue[5])
    put_px(img, 16, 22, blue[4])
    put_px(img, 10, 25, blue[4])

    # Paint short neck & flared glass mouth rim
    for y in range(8, 12):
        put_px(img, 14, y, glass[5])
        put_px(img, 15, y, glass[4])
        put_px(img, 16, y, tile[4])
        put_px(img, 17, y, glass[2])
    # Subtle bottom of cork visible through the glass neck at y=8
    put_px(img, 15, 8, straw[3])
    put_px(img, 16, 8, straw[2])
    # Elliptical neck-to-shoulder glass collar seam at y=11..12
    put_px(img, 14, 11, glass[5])
    put_px(img, 15, 12, glass[6])
    put_px(img, 16, 12, glass[5])
    put_px(img, 17, 11, glass[3])

    # Flared glass lip collar (y=5..7)
    for x in range(12, 20):
        put_px(img, x, 5, glass[5] if x <= 15 else glass[3])
    for x in range(11, 21):
        if x in (12, 13, 14):
            put_px(img, x, 6, white[6] if x == 13 else glass[6])
        elif x <= 17:
            put_px(img, x, 6, glass[5])
        else:
            put_px(img, x, 6, glass[3])
    for x in range(12, 20):
        put_px(img, x, 7, glass[4] if x <= 15 else glass[2])

    # Outer dark glass outline (glass[0]) wherever glass meets background/shadow
    for (x, y) in all_glass:
        if (x, y) in in_cork:
            continue
        is_outer = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_glass and (nx, ny) not in in_cork:
                is_outer = True
                break
        if is_outer:
            put_px(img, x, y, glass[0])

    # Crisp curved glossy specular highlight on the front glass face
    for y in (16, 17, 18, 21):
        put_px(img, 8, y, white[6])
    put_px(img, 9, 15, glass[6])
    put_px(img, 8, 22, glass[6])
    put_px(img, 9, 23, glass[5])

    # Paint cork stopper at the top with clear 3/4 oval top plane
    for (x, y) in in_cork:
        is_cork_outer = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in in_cork and (nx, ny) not in all_glass:
                is_cork_outer = True
                break
        if is_cork_outer:
            put_px(img, x, y, wood[0])
        elif y == 2:
            # 3/4 top flat circular face of the cork
            put_px(img, x, y, cedar[6] if x <= 15 else cedar[5])
        elif y == 5:
            # Seated base crease inside flared glass mouth
            put_px(img, x, y, cedar[1] if x >= 16 else cedar[2])
        else:
            if x == 14:
                put_px(img, x, y, cedar[4])
            elif x == 15:
                put_px(img, x, y, cedar[3])
            elif x == 16:
                put_px(img, x, y, cedar[2])
            else:
                put_px(img, x, y, cedar[1])
    # Small cork grain pixel
    put_px(img, 16, 3, wood[2])

    return img


def draw_nesting_powder_scoops() -> Image.Image:
    """32x32 four brass measuring scoops of different sizes nested inside each
    other on a small tray, each a round cup with a straight handle, and white
    powder in the top smallest scoop."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kawara = PAL["kawara"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow below the small tray
    draw.line([(3, 29), (28, 29)], fill=asphalt[0])
    put_px(img, 2, 29, asphalt[1])
    put_px(img, 29, 29, asphalt[1])

    # 2. Small dark slate/iron tray in strict 3/4 top-down perspective (x=1..30, y=12..28)
    # Top plane (y=12..25) + raised rim + 3px front depth (y=26..28)
    for y in range(12, 29):
        for x in range(1, 31):
            # Chamfer outer corners by 1px
            if (x in (1, 30)) and (y in (12, 28)):
                continue
            # Outer contour of tray
            if (
                y in (12, 28)
                or x in (1, 30)
                or (x in (2, 29) and y in (12, 28))
            ):
                put_px(img, x, y, kawara[0])
            elif y == 13:
                # Back raised top rim catching top-left light
                put_px(img, x, y, kawara[5] if x <= 14 else kawara[4])
            elif y == 25:
                # Front raised top rim
                put_px(img, x, y, kawara[4] if x <= 15 else kawara[3])
            elif x == 2 and 13 <= y <= 25:
                # Left raised top rim
                put_px(img, x, y, kawara[5] if y <= 19 else kawara[4])
            elif x == 29 and 13 <= y <= 25:
                # Right raised top rim
                put_px(img, x, y, kawara[3] if y <= 19 else kawara[2])
            elif y == 26:
                # Upper row of tray front face
                put_px(img, x, y, kawara[2] if x <= 17 else kawara[1])
            elif y == 27:
                # Lower row of tray front face
                put_px(img, x, y, kawara[1])
            else:
                # Recessed flat tray bed (x=3..28, y=14..24)
                if y == 14 or x == 3:
                    # 1px inner rim drop shadow
                    put_px(img, x, y, kawara[1])
                else:
                    put_px(img, x, y, kawara[2] if (x + y) < 42 else kawara[1])

    # Cast contact shadow of largest bottom scoop & handle on the tray bed
    for y in range(23, 26):
        for x in range(5, 20):
            if y == 25 and (x < 7 or x > 17):
                continue
            put_px(img, x, y, kawara[0])
    for x in range(19, 29):
        put_px(img, x, 21, kawara[0])

    # 3. Four nested brass measuring scoops (drawn bottom-to-top: XL, L, M, S)
    # Each scoop: round cup (cx=11.5) + straight horizontal handle extending right
    scoop_specs = [
        # (cy, rx, ry, bowl_drop, inner_rx, inner_ry, hx0, hx1, hy_rows, is_top)
        (17.5, 7.8, 3.8, 2.3, 6.4, 2.5, 19, 27, [17, 18, 19], False),  # Scoop 1 (XL, bottom)
        (14.5, 6.2, 3.2, 1.9, 4.9, 2.0, 17, 25, [14, 15], False),      # Scoop 2 (Large)
        (11.5, 4.8, 2.6, 1.4, 3.6, 1.5, 15, 23, [11, 12], False),      # Scoop 3 (Medium)
        (7.8, 4.0, 2.5, 2.0, 2.9, 1.6, 14, 21, [8, 9], True),          # Scoop 4 (Small, top)
    ]

    cx = 11.5
    prev_inner_pixels: set[tuple[int, int]] = set()

    for (cy, rx, ry, bowl_drop, irx, iry, hx0, hx1, hy_rows, is_top) in scoop_specs:
        rim_mask: set[tuple[int, int]] = set()
        bowl_mask: set[tuple[int, int]] = set()
        inner_mask: set[tuple[int, int]] = set()
        handle_mask: set[tuple[int, int]] = set()

        for y in range(32):
            for x in range(32):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    rim_mask.add((x, y))
                if ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2 <= 1.0:
                    inner_mask.add((x, y))
                # Hemispherical curved bowl wall dropping below the elliptical mouth
                if y > cy:
                    for step in range(1, 9):
                        t = step / 8.0
                        taper = 1.0 - 0.16 * (t ** 1.5)
                        if (
                            ((x - cx) / (rx * taper)) ** 2
                            + ((y - (cy + bowl_drop * t)) / ry) ** 2
                            <= 1.0
                        ):
                            bowl_mask.add((x, y))
                            break

        for y in hy_rows:
            for x in range(hx0, hx1 + 1):
                handle_mask.add((x, y))

        brass_body = rim_mask | bowl_mask | handle_mask

        # 1px 4-connected outline wrapping cleanly around cup + straight handle
        outline_mask: set[tuple[int, int]] = set()
        for (x, y) in brass_body:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in brass_body and 0 <= nx < 32 and 0 <= ny < 32:
                    outline_mask.add((nx, ny))

        for (x, y) in outline_mask:
            # Deep warm crease shadow where a scoop nests inside the cup below
            if (x, y) in prev_inner_pixels and y > cy:
                put_px(img, x, y, orange[0])
            else:
                put_px(img, x, y, yellow[0])

        # Paint curved exterior bowl wall
        for (x, y) in bowl_mask:
            if (x, y) in rim_mask:
                continue
            rel_x = (x - cx) / rx
            if rel_x < -0.35:
                col = yellow[4]
            elif rel_x < 0.15:
                col = yellow[3]
            elif rel_x < 0.55:
                col = yellow[2]
            else:
                col = yellow[1]
            put_px(img, x, y, col)

        # Paint straight horizontal brass handle
        for idx, hy in enumerate(hy_rows):
            for x in range(hx0, hx1 + 1):
                if idx == 0:
                    if x <= hx0 + 2:
                        col = yellow[5]
                    elif x < hx1:
                        col = yellow[4]
                    else:
                        col = yellow[3]
                elif idx == 1:
                    col = yellow[3] if x < hx1 - 1 else yellow[2]
                else:
                    col = yellow[1]
                put_px(img, x, hy, col)

        # Paint gleaming 3/4 elliptical brass cup rim
        for (x, y) in rim_mask:
            if (x, y) in inner_mask:
                continue
            rel_x = (x - cx) / rx
            if y >= cy and rel_x < 0.15:
                col = yellow[5]
            elif y <= cy and rel_x < 0.0:
                col = yellow[5] if rel_x > -0.65 else yellow[4]
            elif rel_x < 0.45:
                col = yellow[4]
            else:
                col = yellow[3]
            put_px(img, x, y, col)

        # Paint concave hollow interior of the round brass cup
        for (x, y) in inner_mask:
            rel_x = (x - cx) / max(irx, 1.0)
            if rel_x > 0.55:
                col = yellow[2]
            elif rel_x > 0.2:
                col = yellow[1]
            elif y < cy:
                col = orange[0]
            else:
                col = yellow[0]
            put_px(img, x, y, col)

        # Little mound of white powder inside the top (smallest) scoop
        if is_top:
            powder_pixels = {
                # Soft bright top-left mound peak
                (10, 6): white[6],
                (11, 6): white[6],
                (10, 7): white[6],
                (11, 7): white[6],
                # Upper-mid powder slope
                (12, 6): white[5],
                (9, 7): white[5],
                (12, 7): white[5],
                (10, 8): white[5],
                (11, 8): white[5],
                # Lower-mid slope
                (9, 8): white[4],
                (12, 8): white[4],
                (13, 7): white[4],
                (10, 9): white[4],
                (11, 9): white[4],
                # Soft shaded right/front powder edge tucked inside the golden rim
                (13, 8): white[3],
                (9, 9): white[3],
                (12, 9): white[3],
                (13, 9): white[2],
            }
            for (px, py), pcol in powder_pixels.items():
                put_px(img, px, py, pcol)

        prev_inner_pixels = inner_mask

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-flattened-potion-flask": draw_flattened_potion_flask(),
        "fa-nesting-powder-scoops": draw_nesting_powder_scoops(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()