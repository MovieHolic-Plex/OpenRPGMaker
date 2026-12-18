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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for colors in PAL.values()
    for c in colors
}


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def is_mask_edge(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_lemon_slice_tube() -> Image.Image:
    """32x32: Wide clear cylinder on a flat glass foot, lemon slice leaning above
    the open rim, and thick yellow rind stripes visible down the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    glass = PAL["glass"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    white = PAL["white"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the flat glass foot (shifted down-right)
    for y in range(26, 31):
        for x in range(5, 29):
            dx = (x - 16.5) / 11.2
            dy = (y - 28.2) / 2.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, ink[0] if d2 <= 0.65 else pavement[0])

    # 2. Flat circular glass foot in 3/4 view
    foot_top = set()
    foot_all = set()
    for y in range(22, 30):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.6
            dy_t = (y - 25.7) / 2.5
            dy_b = (y - 27.1) / 2.5
            in_top = (dx * dx + dy_t * dy_t) <= 1.0
            in_bot = (dx * dx + dy_b * dy_b) <= 1.0
            if in_top:
                foot_top.add((x, y))
            if in_top or in_bot or (abs(dx) <= 1.0 and 25.7 <= y <= 27.1):
                foot_all.add((x, y))

    for (x, y) in foot_all:
        if is_mask_edge(foot_all, x, y):
            put_px(img, x, y, glass[0])
        elif (x, y) not in foot_top:
            # Thick front edge of the glass foot plate
            if x < 12:
                put_px(img, x, y, glass[4])
            elif x < 18:
                put_px(img, x, y, glass[3])
            else:
                put_px(img, x, y, glass[1])
        else:
            # Top surface of flat glass foot
            if x < 10 and y >= 25:
                put_px(img, x, y, glass[6])
            elif x < 14:
                put_px(img, x, y, glass[5])
            elif x < 19:
                put_px(img, x, y, glass[4])
            elif x < 23:
                put_px(img, x, y, glass[3])
            else:
                put_px(img, x, y, glass[2])

    # 3. Wide clear cylinder geometry (x=7..24)
    cx = 15.5
    rx = 8.5
    rim_cy = 10.2
    rim_ry = 3.0
    base_cy = 24.4
    base_ry = 2.2

    # Back open mouth cavity (drawn behind the leaning lemon slice)
    mouth_mask = set()
    for y in range(6, 15):
        for x in range(7, 25):
            dx = (x - cx) / rx
            dy = (y - rim_cy) / rim_ry
            if dx * dx + dy * dy <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in mouth_mask:
        if is_mask_edge(mouth_mask, x, y) and y <= 10:
            put_px(img, x, y, glass[0])
        elif (x, y - 1) not in mouth_mask and y <= 10:
            put_px(img, x, y, glass[5] if x < 16 else glass[3])
        else:
            # Interior glass cavity: shaded left wall, lit inner-right wall
            if x < 11:
                put_px(img, x, y, glass[1])
            elif x < 17:
                put_px(img, x, y, glass[2])
            elif x < 22:
                put_px(img, x, y, glass[3])
            else:
                put_px(img, x, y, glass[4])

    # 4. Leaning lemon slice rising out of the open rim (y=2..12)
    slice_mask = set()
    slice_coords = {}
    scx, scy = 16.2, 8.4
    ang = 0.26
    ca, sa = math.cos(ang), math.sin(ang)
    ru, rv = 6.8, 6.2
    for y in range(1, 13):
        for x in range(8, 25):
            dx = x - scx
            dy = y - scy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            r = math.sqrt((u / ru) ** 2 + (v / rv) ** 2)
            # Clip bottom of leaning slice inside the tube mouth
            nx = max(-1.0, min(1.0, (x - cx) / rx))
            y_front_clip = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            if r <= 1.0 and y <= y_front_clip + 0.4:
                slice_mask.add((x, y))
                slice_coords[(x, y)] = (u, v, r)

    for (x, y) in slice_mask:
        u, v, r = slice_coords[(x, y)]
        if is_mask_edge(slice_mask, x, y) and y < 11:
            put_px(img, x, y, yellow[0])
        elif r >= 0.77:
            # Outer yellow lemon rind on leaning slice
            if x + y < 22:
                put_px(img, x, y, yellow[5])
            elif x < 19:
                put_px(img, x, y, yellow[4])
            else:
                put_px(img, x, y, yellow[3])
        elif r >= 0.62:
            # White/cream pith ring
            put_px(img, x, y, cream[6] if x < 18 else cream[5])
        elif r <= 0.17:
            # Central citrus pith core
            put_px(img, x, y, cream[6])
        else:
            # Radial citrus pulp segments with pale membranes
            theta = (math.atan2(v, u) + math.pi) * (180.0 / math.pi)
            spoke_dist = min(theta % 52.0, 52.0 - (theta % 52.0))
            if spoke_dist < 8.5:
                put_px(img, x, y, cream[5] if x >= 17 else cream[6])
            else:
                if (x + y) % 4 == 0 and x < 18:
                    put_px(img, x, y, yellow[5])
                elif x < 17:
                    put_px(img, x, y, yellow[4])
                elif x < 20:
                    put_px(img, x, y, yellow[3])
                else:
                    put_px(img, x, y, yellow[2])

    # 5. Cylinder front body & thick stacked yellow rind stripes visible down the front
    for x in range(7, 25):
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_front = int(round(rim_cy + rim_ry * arc))
        y_bot_front = int(round(base_cy + base_ry * arc))

        for y in range(int(round(rim_cy)), y_bot_front + 1):
            if x == 7 or x == 24:
                put_px(img, x, y, glass[0])
                continue
            if y < y_top_front:
                continue

            if y == y_bot_front:
                put_px(img, x, y, glass[0])
                continue
            if y == y_bot_front - 1:
                # Thick clear glass cylinder floor refraction
                put_px(img, x, y, glass[5] if x < 14 else (glass[4] if x < 19 else glass[2]))
                continue

            # Front open glass rim crossing in front of the leaning lemon slice
            if y == y_top_front:
                if 9 <= x <= 14:
                    put_px(img, x, y, white[6])
                elif x <= 18:
                    put_px(img, x, y, glass[6])
                else:
                    put_px(img, x, y, glass[4])
                continue
            if y == y_top_front + 1:
                put_px(img, x, y, glass[4] if x < 14 else (glass[3] if x < 20 else glass[2]))
                continue

            # Clear vertical side wall thickness of the glass tube
            if x == 8:
                put_px(img, x, y, glass[5] if y % 2 == 0 else glass[4])
                continue
            if x == 23:
                put_px(img, x, y, glass[2] if y < 21 else glass[1])
                continue

            # Curved interior coordinates for thick yellow rind stripes down the front
            rel_y = y - (y_top_front + 2)
            # 3 thick yellow rind stripes (3px tall each) separated by 1px pith/glass seams
            band_pos = rel_y % 4
            band_idx = rel_y // 4

            if band_idx >= 3:
                # Clear glass cushion at very bottom of tube interior
                put_px(img, x, y, glass[4] if x < 15 else glass[2])
            elif band_pos == 3:
                # Thin seam between stacked slices: pith hint + refracted shadow
                if x < 13:
                    put_px(img, x, y, cream[4])
                elif x < 18:
                    put_px(img, x, y, yellow[1])
                else:
                    put_px(img, x, y, glass[2])
            else:
                # Thick yellow rind stripe shaded cylindrically from left to right
                if band_pos == 0 and 10 <= x <= 17:
                    # Top pith edge of the slice visible against the glass
                    col = cream[5] if x < 14 else yellow[5]
                elif x <= 10:
                    col = yellow[4]
                elif x <= 14:
                    col = yellow[5] if (x + y) % 3 != 0 else yellow[4]
                elif x <= 18:
                    col = yellow[4] if (x + band_pos) % 2 == 0 else yellow[3]
                elif x <= 20:
                    col = yellow[2]
                else:
                    col = yellow[1]
                put_px(img, x, y, col)

    # 6. Glossy vertical glass specular reflection bar over the front of the cylinder
    for y in range(13, 25):
        if y in (14, 15, 18, 19, 22):
            put_px(img, 10, y, white[6])
            put_px(img, 11, y, glass[6])
        elif y in (16, 20, 23):
            put_px(img, 10, y, glass[6])
        if y in (15, 19, 22):
            put_px(img, 22, y, glass[4])

    return img


def draw_indigo_dipped_fleece() -> Image.Image:
    """32x16: Single fleece folded into three broad scallops, cream wool across
    the top and a deep indigo dip line around the thick front fold."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cream = PAL["cream"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Define 3 broad scallop lobes across x=1..30
    lobes = [
        (5.6, 4.9, 0),   # Left scallop
        (15.5, 5.7, 1),  # Middle scallop (projects 1px forward)
        (25.4, 4.9, 2),  # Right scallop
    ]

    col_bounds = {}
    fleece_mask = set()
    for x in range(1, 31):
        best = None
        for cx, hw, idx in lobes:
            norm = abs(x - cx) / hw
            if best is None or norm < best[0]:
                best = (norm, cx, hw, idx)
        norm, cx, hw, idx = best
        arch = math.sqrt(max(0.0, 1.0 - min(1.0, norm) ** 2))

        # Gently woolly back contour echoing the 3 folded scallops
        tuft_back = 1 if x in (4, 7, 14, 17, 24, 27) else 0
        y_top = int(round(3.4 - 2.1 * arch))
        if tuft_back and y_top > 1:
            y_top -= 1
        if x in (1, 30):
            y_top = max(y_top, 4)
        elif x in (2, 29):
            y_top = max(y_top, 3)

        # Broad scalloped thick front fold contour
        front_amp = 3.3 if idx == 1 else 2.5
        base_line = 10.7 if idx == 1 else 10.5
        y_bot = int(round(base_line + front_amp * arch))
        if x in (1, 30):
            y_bot = min(y_bot, 11)
        y_bot = min(14, max(y_top + 5, y_bot))

        # Deep indigo dip line wrapping around the thick front fold
        wick = -1 if x in (5, 13, 18, 25) else 0
        y_dip = y_bot - 4 + wick

        col_bounds[x] = (y_top, y_bot, y_dip, idx, cx)
        for y in range(y_top, y_bot + 1):
            fleece_mask.add((x, y))

    # 1. Soft opaque contact shadow tucked under the three scallops
    for x, (y_top, y_bot, y_dip, idx, cx) in col_bounds.items():
        sy = y_bot + 1
        if sy < 16 and 2 <= x <= 29:
            col = ink[0] if 3 <= x <= 28 else pavement[0]
            put_px(img, x, sy, col)
        # Extra tuck shadow in the two scallop notches
        if x in (10, 11, 20, 21) and y_bot + 2 < 16:
            put_px(img, x, y_bot + 2, pavement[0])

    # 2. Render cream wool top plane and indigo-dipped thick front fold
    for (x, y) in fleece_mask:
        y_top, y_bot, y_dip, idx, cx = col_bounds[x]

        # Material-specific darkest ramp outline
        if is_mask_edge(fleece_mask, x, y):
            if y >= y_dip:
                put_px(img, x, y, navy[0])
            else:
                put_px(img, x, y, cream[0])
            continue

        in_valley = x in (10, 11, 20, 21)
        dx_lobe = x - cx

        if y < y_dip:
            # Cream wool top plane (~45-50% height) with soft tufted texture & fold valleys
            if in_valley:
                col = cream[2] if y >= y_dip - 2 else cream[3]
            elif y == y_top + 1 and dx_lobe <= 1.5 and idx != 2:
                col = cream[6]
            elif (x + y * 2) % 5 == 0 and dx_lobe < 1.8 and y < y_dip - 1:
                col = cream[6]
            elif (x * 3 + y) % 6 == 0 and y >= y_top + 2:
                col = cream[3]
            elif idx == 2 and dx_lobe > 1.0:
                col = cream[3] if y >= y_dip - 2 else cream[4]
            elif dx_lobe < 0.8:
                col = cream[5]
            else:
                col = cream[4]
            put_px(img, x, y, col)

        elif y == y_dip:
            # Wicked indigo dye transition line across the thick front fold
            if in_valley or (idx == 2 and dx_lobe > 1.5):
                col = navy[3]
            elif dx_lobe < 0.5:
                col = blue[4] if x % 2 == 0 else navy[4]
            else:
                col = navy[4] if x % 2 == 0 else blue[3]
            put_px(img, x, y, col)

        else:
            # Deep indigo thick front fold (volume + folded double-layer crease)
            depth_from_bot = y_bot - y
            if in_valley:
                col = navy[1]
            elif depth_from_bot == 1:
                # Underside roll crease of the folded fleece front
                col = navy[1] if dx_lobe >= -0.5 else navy[2]
            elif y == y_dip + 1:
                if dx_lobe < 0.0 and idx != 2:
                    col = blue[3]
                elif dx_lobe < 2.0:
                    col = blue[2]
                else:
                    col = navy[3]
            else:
                if dx_lobe < -0.5 and idx != 2:
                    col = blue[2]
                elif dx_lobe < 1.8:
                    col = navy[2]
                else:
                    col = navy[1]
            put_px(img, x, y, col)

    return img


def draw_small_cap(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cup_tilted: bool,
    clip_box: tuple[int, int, int, int],
) -> None:
    """Draws one overlapping brown acorn cap clipped inside the hopper's square mouth."""
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    x0, y0, x1, y1 = clip_box

    mask = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 2)):
        for x in range(int(cx - rx - 2), int(cx + rx + 2)):
            if not (x0 <= x <= x1 and y0 <= y <= y1):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        if is_mask_edge(mask, x, y):
            put_px(img, x, y, darkwood[0])
            continue

        dx = (x - cx) / rx
        dy = (y - cy) / ry

        if cup_tilted and dy < 0.15 and abs(dx) < 0.65:
            # Dark concave inner cup hollow visible on tilted cap
            put_px(img, x, y, darkwood[1] if dx < 0.0 else wood[2])
        else:
            # Scaly oak acorn cap dome
            scaly = (x + y) % 2 == 0
            if dx + dy < -0.35:
                put_px(img, x, y, floorwood[4] if scaly else wood[5])
            elif dx < 0.25:
                put_px(img, x, y, wood[5] if scaly else wood[3])
            else:
                put_px(img, x, y, wood[3] if scaly else wood[1])

    # Small woody stem nub on dome-up caps
    if not cup_tilted:
        sx, sy = int(round(cx)), int(round(cy - ry))
        if x0 <= sx <= x1 and y0 <= sy <= y1:
            put_px(img, sx, sy, wood[5])
            if y0 <= sy - 1 <= y1:
                put_px(img, sx, sy - 1, darkwood[0])


def draw_acorn_cap_hopper() -> Image.Image:
    """32x32: Tipped wooden bin showing overlapping brown acorn caps inside its
    square mouth, with one large cap resting cup-up against the front board."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadows under bin skids and foreground acorn cap
    for y in range(26, 30):
        for x in range(4, 29):
            if y == 26 and 5 <= x <= 27:
                put_px(img, x, y, pavement[0])
            elif y in (27, 28) and 5 <= x <= 28:
                put_px(img, x, y, ink[0] if 6 <= x <= 26 else pavement[0])
    for y in range(28, 31):
        for x in range(10, 23):
            dx = (x - 16.2) / 6.2
            dy = (y - 29.0) / 1.8
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, ink[0] if dx * dx + dy * dy <= 0.6 else pavement[0])

    # 2. Tipped wooden bin outer body & top angled hood plane (3/4 top-down)
    # Top plane (y=2..7, flaring slightly forward from x=6..25 to x=5..26)
    for y in range(2, 8):
        xl = 6 if y <= 4 else 5
        xr = 25 if y <= 4 else 26
        for x in range(xl, xr + 1):
            if y == 2 or x == xl or x == xr:
                put_px(img, x, y, cedar[0])
            elif y == 5:
                # Horizontal plank join seam across top hood
                put_px(img, x, y, cedar[3] if x < 16 else cedar[2])
            else:
                if x < 13:
                    col = cedar[6] if (x + y) % 5 != 0 else cedar[5]
                elif x < 20:
                    col = cedar[5]
                else:
                    col = cedar[4]
                put_px(img, x, y, col)

    # Side cheeks & square mouth frame (y=7..27, x=4..27)
    for y in range(7, 27):
        for x in range(4, 28):
            # Outer side cheek thickness showing forward tilt
            if x == 4:
                if 7 <= y <= 25:
                    put_px(img, x, y, cedar[0])
                continue
            if x == 27:
                if 7 <= y <= 25:
                    put_px(img, x, y, cedar[0])
                continue

            # Top rim beam of the tilted square mouth (y=7..8)
            if y == 7:
                if x in (5, 26):
                    put_px(img, x, y, cedar[0])
                else:
                    put_px(img, x, y, cedar[6] if x < 17 else cedar[5])
                continue
            if y == 8:
                if x == 5:
                    put_px(img, x, y, cedar[5])
                elif x == 26:
                    put_px(img, x, y, cedar[2])
                else:
                    put_px(img, x, y, cedar[0])
                continue

            # Left and right side boards framing the square mouth (y=9..18)
            if 9 <= y <= 18:
                if x == 5:
                    put_px(img, x, y, cedar[5] if y < 15 else cedar[4])
                elif x == 6:
                    put_px(img, x, y, cedar[0])
                elif x == 25:
                    # Inner right cheek catches top-left light
                    put_px(img, x, y, cedar[4] if y < 16 else cedar[3])
                elif x == 26:
                    put_px(img, x, y, cedar[2] if y < 15 else cedar[1])
                continue

            # Top lip of the front retaining board (y=19)
            if y == 19:
                if x in (5, 26):
                    put_px(img, x, y, cedar[4] if x == 5 else cedar[2])
                else:
                    put_px(img, x, y, cedar[6] if x < 16 else cedar[5])
                continue

            # Sturdy front board (y=20..25)
            if 20 <= y <= 25:
                if x == 5:
                    col = cedar[4] if y < 24 else cedar[3]
                elif x == 26:
                    col = cedar[1]
                else:
                    # Wood grain and top-left lighting across the front board
                    if x < 12:
                        col = cedar[5] if y <= 21 else cedar[4]
                    elif x < 20:
                        col = cedar[4] if y <= 22 else cedar[3]
                    else:
                        col = cedar[3] if y <= 21 else cedar[2]
                    if (x + y * 3) % 7 == 0 and 7 <= x <= 24:
                        col = cedar[3] if x < 16 else cedar[2]
                put_px(img, x, y, col)
                continue

            # Bottom outline of front board (y=26)
            if y == 26 and 5 <= x <= 26:
                put_px(img, x, y, cedar[0])

    # Corner joinery pegs on the front board + bottom corner wooden skids
    for px_x in (6, 24):
        for py_y in (21, 24):
            put_px(img, px_x, py_y, cedar[1])
    for x in (5, 6, 7, 8, 23, 24, 25, 26):
        put_px(img, x, 26, cedar[3] if x < 15 else cedar[1])
        put_px(img, x, 27, cedar[0])
    put_px(img, 5, 26, cedar[0])
    put_px(img, 8, 26, cedar[0])
    put_px(img, 23, 26, cedar[0])
    put_px(img, 26, 26, cedar[0])

    # 3. Deep interior recess & overlapping brown acorn caps inside the square mouth
    mouth_clip = (7, 9, 24, 18)
    for y in range(9, 19):
        for x in range(7, 25):
            put_px(img, x, y, darkwood[0] if (y <= 11 or x <= 8) else darkwood[1])

    # Back, middle, and front tiers of overlapping brown acorn caps
    caps_spec = [
        (10.0, 11.2, 3.2, 2.3, False),
        (15.8, 11.0, 3.4, 2.4, True),
        (21.2, 11.4, 3.2, 2.3, False),
        (8.8, 14.2, 3.3, 2.5, True),
        (13.6, 13.8, 3.5, 2.5, False),
        (18.8, 14.0, 3.4, 2.5, False),
        (22.6, 14.8, 3.0, 2.4, True),
        (11.0, 16.8, 3.6, 2.6, False),
        (16.4, 16.6, 3.7, 2.6, True),
        (21.2, 17.0, 3.4, 2.5, False),
    ]
    for (ccx, ccy, crx, cry, tilted) in caps_spec:
        draw_small_cap(img, ccx, ccy, crx, cry, tilted, mouth_clip)

    # Re-assert crisp inner top shadow of front board lip where caps tuck behind
    for x in range(7, 25):
        put_px(img, x, 19, cedar[6] if x < 16 else cedar[5])

    # 4. Cast shadow from the large foreground cap onto the front board behind/right
    for y in range(22, 26):
        for x in range(20, 24):
            if x - 20 <= y - 21:
                put_px(img, x, y, cedar[1] if x <= 21 else cedar[2])

    # 5. One large acorn cap resting cup-up against the front board (x=10..21, y=21..29)
    cap_mask = set()
    lcx = 15.5
    for y in range(21, 29):
        for x in range(10, 22):
            dx = (x - lcx) / 6.0
            if y <= 23:
                # Upper open cup ellipse half
                dy = (y - 23.2) / 2.3
                if dx * dx + dy * dy <= 1.0:
                    cap_mask.add((x, y))
            else:
                # Rounded scaly outer bowl curving down to y=28
                dy = (y - 23.0) / 5.3
                if dx * dx + dy * dy <= 1.0:
                    cap_mask.add((x, y))

    # Tiny stem stub underneath the cup-up acorn cap
    cap_mask.add((15, 29))
    cap_mask.add((16, 29))

    for (x, y) in cap_mask:
        if is_mask_edge(cap_mask, x, y):
            put_px(img, x, y, darkwood[0])
            continue

        # Concave open cup interior at top (y=22..24) vs thick rim vs scaly outer bowl
        dx_cup = (x - lcx) / 4.6
        dy_cup = (y - 23.1) / 1.35
        r_cup = dx_cup * dx_cup + dy_cup * dy_cup

        dx_rim = (x - lcx) / 5.4
        dy_rim = (y - 23.2) / 2.0
        r_rim = dx_rim * dx_rim + dy_rim * dy_rim

        if r_cup <= 1.0:
            # Inside concave cup bowl: shaded inner-left wall, lit inner-right wall
            if x <= 13:
                put_px(img, x, y, darkwood[1])
            elif x <= 15:
                put_px(img, x, y, darkwood[3])
            elif x <= 17:
                put_px(img, x, y, wood[4])
            else:
                put_px(img, x, y, wood[5])
        elif r_rim <= 1.0 and y <= 25:
            # Thick fibrous cup rim surrounding the hollow
            if x <= 15:
                put_px(img, x, y, floorwood[5] if (x + y) % 2 == 0 else wood[6])
            elif x <= 18:
                put_px(img, x, y, wood[5])
            else:
                put_px(img, x, y, wood[4])
        else:
            # Cross-scaled brown exterior underside of the large acorn cap
            scaly = (x + y) % 2 == 0
            if x <= 13:
                put_px(img, x, y, floorwood[4] if scaly else wood[4])
            elif x <= 16:
                put_px(img, x, y, wood[5] if scaly else wood[3])
            elif x <= 18:
                put_px(img, x, y, wood[4] if scaly else wood[2])
            else:
                put_px(img, x, y, wood[2] if scaly else wood[1])

    return img


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lemon-slice-tube", (32, 32), draw_lemon_slice_tube()),
        ("fa-indigo-dipped-fleece", (32, 16), draw_indigo_dipped_fleece()),
        ("fa-acorn-cap-hopper", (32, 32), draw_acorn_cap_hopper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()