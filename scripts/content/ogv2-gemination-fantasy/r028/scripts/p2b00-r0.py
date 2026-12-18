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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_span(img, y, x1, x2, color):
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put_px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_lifting_stone():
    """32x32 polished black lifting stone on a flat heel with broad rectangular handhold."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    k = RAMPS["kuro"]
    p = RAMPS["pavement"]

    # Ground contact shadow (opaque dark ramp shades)
    fill_span(img, 28, 6, 26, p[1])
    fill_span(img, 28, 7, 25, p[0])
    fill_span(img, 29, 6, 26, p[1])
    fill_span(img, 29, 8, 24, p[0])
    fill_span(img, 30, 10, 22, p[1])
    fill_span(img, 30, 12, 20, p[0])

    # Heavy oval stone contour narrowing into a flat heel at y=25..28
    row_bounds = {
        2: (11, 20),
        3: (9, 22),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (5, 26),
        22: (5, 26),
        23: (6, 25),
        24: (6, 25),
        25: (7, 24),
        26: (7, 24),
        27: (7, 24),
        28: (8, 23),
    }

    for y, (xl, xr) in row_bounds.items():
        for x in range(xl, xr + 1):
            # Outer material outline in kuro[0]
            if y == 2 or y == 28 or x == xl or x == xr:
                put_px(img, x, y, k[0])
                continue
            prev_xl, prev_xr = row_bounds.get(y - 1, (32, -1))
            next_xl, next_xr = row_bounds.get(y + 1, (32, -1))
            if x < prev_xl or x > prev_xr or x < next_xl or x > next_xr:
                put_px(img, x, y, k[0])
                continue

            # 3/4 Top plane front ridge curve (visible top crown ~32% of height)
            dx_norm = (x - 15.5) / 12.0
            crown_front_y = int(round(6.8 + 2.2 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))

            if y < crown_front_y:
                # Broad rounded 3/4 top surface of the lifting stone
                dist_tl = math.hypot((x - 11.5) / 6.5, (y - 4.8) / 2.6)
                if dist_tl < 0.45:
                    col = k[7]
                elif dist_tl < 0.9:
                    col = k[6]
                elif dist_tl < 1.55:
                    col = k[5]
                elif x < 21:
                    col = k[4]
                else:
                    col = k[3]
                put_px(img, x, y, col)
            elif y == crown_front_y:
                # Top-to-front glossy bevel knuckle
                if x <= 14:
                    col = k[6]
                elif x <= 20:
                    col = k[5]
                else:
                    col = k[4]
                put_px(img, x, y, col)
            else:
                # Heavy polished front face shading (top-left light + right shadow + subtle rim bounce)
                nx = (x - 15.5) / 12.5
                ny = (y - 16.5) / 11.5
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.8 + ny * ny * 0.55)))
                dot = -0.62 * nx - 0.42 * ny + 0.66 * nz

                if x == xr - 1 and 12 <= y <= 23:
                    col = k[2]  # subtle polished bounce light on far right rim
                elif dot > 0.78:
                    col = k[5]
                elif dot > 0.56:
                    col = k[4]
                elif dot > 0.30:
                    col = k[3]
                elif dot > 0.05:
                    col = k[2]
                else:
                    col = k[1]
                put_px(img, x, y, col)

    # Polished black obsidian vertical-curved specular sheen on left belly
    for sx, sy, shade in [
        (6, 12, 5), (6, 13, 6), (6, 14, 7), (6, 15, 7), (6, 16, 6), (6, 17, 6),
        (7, 13, 5), (7, 14, 6), (7, 15, 6), (7, 16, 5), (7, 18, 6), (7, 19, 5),
        (8, 21, 5), (9, 22, 4),
    ]:
        put_px(img, sx, sy, k[shade])

    # Subtle dwarven chiseled flat-heel step at y=24..27 so the flat resting heel reads clearly
    for x in range(8, 24):
        groove_y = 24 if (x <= 9 or x >= 22) else 25
        ledge_y = groove_y + 1
        put_px(img, x, groove_y, k[1])
        if x <= 13:
            put_px(img, x, ledge_y, k[5] if x <= 10 else k[4])
        elif x <= 18:
            put_px(img, x, ledge_y, k[3])
        else:
            put_px(img, x, ledge_y, k[2])
    for x in range(8, 24):
        if x <= 11:
            put_px(img, x, 27, k[3])
        elif x <= 17:
            put_px(img, x, 27, k[2])
        else:
            put_px(img, x, 27, k[1])

    # Subtle dwarven geometric keystone mark carved into center belly
    for rx, ry, shade in [
        (15, 18, 1), (16, 18, 1),
        (14, 19, 1), (15, 19, 4), (16, 19, 3), (17, 19, 1),
        (15, 20, 1), (16, 20, 4), (17, 20, 3),
        (15, 21, 4), (16, 21, 1),
    ]:
        put_px(img, rx, ry, k[shade])

    # Broad rectangular handhold pierced near the top (x=9..22, y=9..15)
    # Outer cutout border in kuro[0]
    fill_span(img, 9, 10, 21, k[0])
    for hy in range(10, 15):
        put_px(img, 9, hy, k[0])
        put_px(img, 22, hy, k[0])
        # Catch-light on right outer bevel of cutout
        put_px(img, 23, hy, k[4] if hy <= 12 else k[3])

    # Inner left tunnel wall thickness visible in 3/4 top-down view
    for hy in range(10, 14):
        put_px(img, 10, hy, k[1])
        put_px(img, 11, hy, k[2] if hy >= 12 else k[1])

    # Pierced transparent slot at top of tunnel (fully bordered by kuro[0])
    for hy in (10, 11):
        put_px(img, 12, hy, k[0])
        put_px(img, 21, hy, k[0])
        for hx in range(13, 21):
            put_px(img, hx, hy, TRANSPARENT)

    # Back-bottom outline of pierced slot / inner tunnel floor
    fill_span(img, 12, 12, 21, k[0])

    # Broad inner bottom floor of the rectangular handhold visible in 3/4 perspective
    for hx in range(10, 22):
        if hx <= 11:
            c13, c14 = k[2], k[3]
        elif hx <= 17:
            c13, c14 = k[4], k[5]
        else:
            c13, c14 = k[3], k[4]
        put_px(img, hx, 13, c13)
        put_px(img, hx, 14, c14)

    # Polished front-bottom lip of the rectangular handhold
    put_px(img, 9, 15, k[3])
    for hx in range(10, 22):
        if hx <= 15:
            put_px(img, hx, 15, k[6])
        elif hx <= 19:
            put_px(img, hx, 15, k[5])
        else:
            put_px(img, hx, 15, k[4])
    put_px(img, 22, 15, k[2])

    return img


def draw_great_padlock():
    """32x32 chest-sized brass padlock standing on square base, dark shackle swung sideways, large keyhole."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    b = RAMPS["yellow"]   # Brass ramp (outline b[0] = #4a3020)
    k = RAMPS["kuro"]     # Dark forged iron shackle & keyhole interior (outline k[0] = #14121f)
    p = RAMPS["pavement"] # Ground contact shadow

    # Contact shadow under square base + small drop shadow under sideways shackle tip
    fill_span(img, 29, 2, 24, p[1])
    fill_span(img, 29, 3, 23, p[0])
    fill_span(img, 30, 3, 23, p[1])
    fill_span(img, 30, 5, 21, p[0])
    fill_span(img, 29, 25, 28, p[1])
    fill_span(img, 29, 26, 27, p[0])

    # 1. Brass Top Plane (square cross-section foreshortened in strict 3/4 view: x=3..22, y=8..15)
    fill_rect(img, 3, 8, 22, 15, b[0])
    for y in range(9, 15):
        for x in range(4, 22):
            if x <= 8 and y <= 11:
                col = b[5] if (x <= 5 and y == 9) else b[4]
            elif x <= 15:
                col = b[4]
            elif x <= 19:
                col = b[3]
            else:
                col = b[2]
            put_px(img, x, y, col)

    # Recessed top panel border gleam & front bevel knuckle at y=15
    for x in range(4, 22):
        if x <= 13:
            put_px(img, x, 15, b[5])
        elif x <= 19:
            put_px(img, x, 15, b[4])
        else:
            put_px(img, x, 15, b[3])

    # Open empty left shackle socket on top plate (proving shackle swung sideways!)
    fill_span(img, 10, 6, 9, b[0])
    for sy in (11, 12):
        put_px(img, 6, sy, k[0])
        put_px(img, 7, sy, k[1])
        put_px(img, 8, sy, k[0])
        put_px(img, 9, sy, k[0])
    fill_span(img, 13, 6, 9, b[5])
    put_px(img, 5, 11, b[2])
    put_px(img, 10, 11, b[4])

    # Raised right brass pivot collar around shackle pivot
    fill_rect(img, 15, 10, 20, 13, b[2])
    fill_span(img, 13, 15, 20, b[5])
    put_px(img, 15, 11, b[4])
    put_px(img, 15, 12, b[4])
    put_px(img, 20, 11, b[1])
    put_px(img, 20, 12, b[1])

    # 2. Brass Front Face (x=3..22, y=16..25)
    for y in range(16, 26):
        put_px(img, 3, y, b[0])
        put_px(img, 22, y, b[0])
        for x in range(4, 22):
            if x == 4:
                col = b[4]
            elif x <= 8:
                col = b[3]
            elif x <= 15:
                col = b[3] if (y <= 17 and x <= 12) else b[2]
            elif x <= 18:
                col = b[2] if y <= 17 else b[1]
            elif x <= 20:
                col = b[1]
            else:
                col = b[2]  # warm bounce light on right edge
            put_px(img, x, y, col)

    # Dwarven chest-scale vertical side strap grooves & corner rivets
    for y in range(17, 25):
        put_px(img, 6, y, b[2] if y < 21 else b[1])
        put_px(img, 19, y, b[1] if y < 21 else b[0])
    for rx, ry in [(5, 17), (5, 24), (20, 17), (20, 24)]:
        put_px(img, rx, ry, b[5] if rx < 12 else b[3])
        put_px(img, rx, ry + 1 if ry < 24 else ry, b[4] if rx < 12 else b[2])

    # Large keyhole cut into the front (x=10..15, y=18..24) with thick 3D brass inner wall
    fill_span(img, 17, 11, 14, b[1])  # upper bevel shadow above bore
    keyhole_rows = {
        18: (11, 14),
        19: (10, 15),
        20: (10, 15),
        21: (11, 14),
        22: (12, 13),
        23: (11, 14),
        24: (11, 14),
    }
    for ky, (kxl, kxr) in keyhole_rows.items():
        put_px(img, kxl - 1, ky, b[1])
        put_px(img, kxr + 1, ky, b[4] if ky <= 21 else b[3])
        for kx in range(kxl, kxr + 1):
            # Show 1px thick inner brass wall on right side of bore in 3/4 top-left light
            if kx == kxr and ky in (19, 20, 23, 24):
                put_px(img, kx, ky, b[1])
            elif ky == 24:
                put_px(img, kx, ky, b[1])
            else:
                put_px(img, kx, ky, k[0])
    # Bright specular catch-light on bottom rim of keyhole
    fill_span(img, 25, 11, 13, b[5])
    put_px(img, 14, 25, b[4])

    # 3. Heavy Stepped Square Base Plinth (x=2..23, y=26..29)
    put_px(img, 2, 26, b[0])
    put_px(img, 23, 26, b[0])
    for x in range(3, 23):
        if x <= 11:
            put_px(img, x, 26, b[5])
        elif x <= 17:
            put_px(img, x, 26, b[4])
        else:
            put_px(img, x, 26, b[3])
    for y in (27, 28):
        put_px(img, 2, y, b[0])
        put_px(img, 23, y, b[0])
        for x in range(3, 23):
            if x == 3:
                col = b[4]
            elif x <= 9:
                col = b[3]
            elif x <= 15:
                col = b[2]
            elif x <= 21:
                col = b[1]
            else:
                col = b[2]
            put_px(img, x, y, col)
    fill_span(img, 29, 2, 23, b[0])

    # 4. Thick Dark Forged Shackle Swung Sideways (pivoting at x=16..19, arching right to x=25..29)
    # Pivot vertical shaft emerging from right collar (x=16..19, y=6..11)
    for y in range(6, 12):
        put_px(img, 16, y, k[0])
        put_px(img, 17, y, k[4])
        put_px(img, 18, y, k[2])
        put_px(img, 19, y, k[0] if y >= 7 else k[1])
    # Rounded bottom of pivot sitting inside brass collar
    fill_span(img, 12, 16, 19, k[0])

    # Upper U-arch swinging out sideways to the right (y=2..6, x=16..29)
    fill_span(img, 2, 19, 26, k[0])

    put_px(img, 18, 3, k[0])
    fill_span(img, 3, 19, 23, k[5])
    fill_span(img, 3, 24, 26, k[4])
    put_px(img, 27, 3, k[0])

    put_px(img, 17, 4, k[0])
    put_px(img, 18, 4, k[4])
    fill_span(img, 4, 19, 22, k[5])
    fill_span(img, 4, 23, 25, k[3])
    fill_span(img, 4, 26, 27, k[2])
    put_px(img, 28, 4, k[0])

    put_px(img, 16, 5, k[0])
    put_px(img, 17, 5, k[4])
    fill_span(img, 5, 18, 19, k[3])
    fill_span(img, 5, 20, 25, k[1])
    fill_span(img, 5, 26, 27, k[3])
    put_px(img, 28, 5, k[1])
    put_px(img, 29, 5, k[0])

    # Inner arch underside outline at y=6 (x=20..24), leaving y=7 clear above padlock back edge
    fill_span(img, 6, 20, 24, k[0])

    # Free right hanging shackle leg with classic padlock locking notch (x=25..29, y=6..15)
    for y in range(6, 12):
        put_px(img, 25, y, k[0])
        put_px(img, 26, y, k[4])
        put_px(img, 27, y, k[3] if y <= 9 else k[2])
        put_px(img, 28, y, k[1])
        put_px(img, 29, y, k[0])

    # Locking notch cut into inner left side at y=12..13
    for y in (12, 13):
        put_px(img, 25, y, TRANSPARENT)
        put_px(img, 26, y, k[0])
        put_px(img, 27, y, k[3])
        put_px(img, 28, y, k[1])
        put_px(img, 29, y, k[0])

    # Lower tip below notch at y=14..15
    put_px(img, 25, 14, k[0])
    put_px(img, 26, 14, k[5])  # glint on notch shelf
    put_px(img, 27, 14, k[3])
    put_px(img, 28, 14, k[1])
    put_px(img, 29, 14, k[0])
    fill_span(img, 15, 26, 28, k[0])

    return img


def draw_forge_radiator():
    """48x32 five rounded cast-iron radiator fins on short feet, deep top gaps, copper valve wheel."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    ir = RAMPS["ibushi"]    # Cast-iron ramp (outline ir[0] = #1f1c2e)
    cu = RAMPS["orange"]    # Copper ramp (outline cu[0] = #4a2028)
    p = RAMPS["pavement"]   # Ground contact shadow

    # 1. Ground contact shadow under feet, suspended fins, and projecting valve wheel
    fill_span(img, 29, 1, 40, p[1])
    fill_span(img, 29, 2, 39, p[0])
    fill_span(img, 30, 1, 39, p[1])
    fill_span(img, 30, 1, 6, p[0])
    fill_span(img, 30, 33, 39, p[0])
    fill_span(img, 29, 42, 45, p[1])

    # 2. Rear corner feet peeking out in 3/4 view + left cast-iron hex plug cap
    # Back-left foot (x=0..2, y=23..26)
    fill_rect(img, 0, 23, 2, 26, ir[0])
    put_px(img, 1, 24, ir[2])
    put_px(img, 1, 25, ir[1])
    # Back-right foot (x=38..40, y=23..26)
    fill_rect(img, 38, 23, 40, 26, ir[0])
    put_px(img, 39, 24, ir[2])
    put_px(img, 39, 25, ir[1])

    # Left end plug boss on Fin 1 (x=0..1, y=14..18)
    for y in range(15, 18):
        put_px(img, 0, y, ir[0])
    put_px(img, 1, 14, ir[0])
    put_px(img, 1, 15, ir[4])
    put_px(img, 1, 16, ir[3])
    put_px(img, 1, 17, ir[1])
    put_px(img, 1, 18, ir[0])

    # 3. Four deep gaps between the 5 fins (x = 7..8, 15..16, 23..24, 31..32)
    # y=3..7 remains completely transparent so deep U-gaps notch visibly into the top plane!
    gap_starts = [7, 15, 23, 31]
    for gx in gap_starts:
        # Recessed upper connecting manifold pipe visible deep down inside each top gap
        put_px(img, gx, 8, ir[0])
        put_px(img, gx + 1, 8, ir[0])
        put_px(img, gx, 9, ir[3])
        put_px(img, gx + 1, 9, ir[2])
        put_px(img, gx, 10, ir[2])
        put_px(img, gx + 1, 10, ir[1])
        # Deep interior shadow between front/rear fin tubes
        for y in range(11, 21):
            put_px(img, gx, y, ir[0])
            put_px(img, gx + 1, y, ir[1] if 13 <= y <= 17 else ir[0])
        # Recessed lower connecting manifold barrel
        put_px(img, gx, 21, ir[2])
        put_px(img, gx + 1, 21, ir[1])
        put_px(img, gx, 22, ir[1])
        put_px(img, gx + 1, 22, ir[0])
        put_px(img, gx, 23, ir[0])
        put_px(img, gx + 1, 23, ir[0])

    # 4. Five Rounded Cast-Iron Radiator Fins (each 6px wide: x = 1, 9, 17, 25, 33)
    fin_starts = [1, 9, 17, 25, 33]
    for idx, fx in enumerate(fin_starts):
        # Rounded back-top arch (y=3..4 tapers inward by 1px on each side, widening top gaps to 4px)
        fill_span(img, 3, fx + 1, fx + 4, ir[0])
        put_px(img, fx + 1, 4, ir[0])
        put_px(img, fx + 2, 4, ir[4])
        put_px(img, fx + 3, 4, ir[3])
        put_px(img, fx + 4, 4, ir[0])

        # Broad 3/4 Top Plane of each rounded fin (y=5..11, ~31% of radiator height)
        for y in range(5, 9):
            put_px(img, fx, y, ir[0])
            put_px(img, fx + 1, y, ir[4])
            put_px(img, fx + 2, y, ir[5])
            put_px(img, fx + 3, y, ir[4])
            put_px(img, fx + 4, y, ir[3] if y >= 7 else ir[2])
            put_px(img, fx + 5, y, ir[0])

        # Bright rounded front-top shoulder knuckle (y=9..11)
        put_px(img, fx, 9, ir[0])
        put_px(img, fx + 1, 9, ir[5])
        put_px(img, fx + 2, 9, ir[6])
        put_px(img, fx + 3, 9, ir[5])
        put_px(img, fx + 4, 9, ir[3])
        put_px(img, fx + 5, 9, ir[0])

        put_px(img, fx, 10, ir[0])
        put_px(img, fx + 1, 10, ir[5])
        put_px(img, fx + 2, 10, ir[6] if idx < 3 else ir[5])
        put_px(img, fx + 3, 10, ir[4])
        put_px(img, fx + 4, 10, ir[3])
        put_px(img, fx + 5, 10, ir[0])

        put_px(img, fx, 11, ir[0])
        put_px(img, fx + 1, 11, ir[4])
        put_px(img, fx + 2, 11, ir[5])
        put_px(img, fx + 3, 11, ir[4])
        put_px(img, fx + 4, 11, ir[2])
        put_px(img, fx + 5, 11, ir[0])

        # Vertical front face of rounded fin with raised central forged rib (y=12..24)
        for y in range(12, 25):
            put_px(img, fx, y, ir[0])
            put_px(img, fx + 5, y, ir[0])
            if y <= 17:
                c1 = ir[4]
                c2 = ir[5] if y <= 14 else ir[4]
                c3 = ir[3]
                c4 = ir[1]
            else:
                c1 = ir[3]
                c2 = ir[4] if y <= 20 else ir[3]
                c3 = ir[2]
                c4 = ir[1]
            put_px(img, fx + 1, y, c1)
            put_px(img, fx + 2, y, c2)
            put_px(img, fx + 3, y, c3)
            put_px(img, fx + 4, y, c4)

        # Forged dwarven boss rivet at manifold height (y=16)
        put_px(img, fx + 2, 16, ir[6] if idx < 3 else ir[5])
        put_px(img, fx + 3, 16, ir[2])

        # Rounded bottom lobe of fin (y=25..26), suspended cleanly above floor on middle fins
        put_px(img, fx, 25, ir[0])
        put_px(img, fx + 1, 25, ir[2])
        put_px(img, fx + 2, 25, ir[3])
        put_px(img, fx + 3, 25, ir[2])
        put_px(img, fx + 4, 25, ir[1])
        put_px(img, fx + 5, 25, ir[0])
        fill_span(img, 26, fx + 1, fx + 4, ir[0])

    # 5. Short Sturdy Cast-Iron Front Feet under end fins (lifting middle fins off floor)
    # Front-left foot under Fin 1 (x=0..5, y=26..29)
    for y in (26, 27):
        put_px(img, 1, y, ir[0])
        put_px(img, 2, y, ir[4])
        put_px(img, 3, y, ir[3])
        put_px(img, 4, y, ir[1])
        put_px(img, 5, y, ir[0])
    put_px(img, 0, 27, ir[0])
    put_px(img, 0, 28, ir[0])
    put_px(img, 1, 28, ir[5])
    put_px(img, 2, 28, ir[4])
    put_px(img, 3, 28, ir[2])
    put_px(img, 4, 28, ir[1])
    put_px(img, 5, 28, ir[0])
    fill_span(img, 29, 0, 5, ir[0])

    # Front-right foot under Fin 5 (x=34..39, y=26..29)
    for y in (26, 27):
        put_px(img, 34, y, ir[0])
        put_px(img, 35, y, ir[4])
        put_px(img, 36, y, ir[3] if y == 26 else ir[2])
        put_px(img, 37, y, ir[1])
        put_px(img, 38, y, ir[0])
    put_px(img, 39, 27, ir[0])
    put_px(img, 34, 28, ir[0])
    put_px(img, 35, 28, ir[4])
    put_px(img, 36, 28, ir[3])
    put_px(img, 37, 28, ir[2])
    put_px(img, 38, 28, ir[1])
    put_px(img, 39, 28, ir[0])
    fill_span(img, 29, 34, 39, ir[0])

    # 6. Projecting Copper Valve Neck & Foreshortened 3/4 Copper Valve Wheel (x=38..46, y=9..23)
    # Horizontal copper valve fitting & stem projecting from Fin 5
    fill_span(img, 14, 38, 40, cu[0])
    put_px(img, 38, 15, cu[3])
    put_px(img, 39, 15, cu[5])
    put_px(img, 40, 15, cu[5])
    put_px(img, 38, 16, cu[2])
    put_px(img, 39, 16, cu[3])
    put_px(img, 40, 16, cu[3])
    fill_span(img, 17, 38, 40, cu[1])
    fill_span(img, 18, 38, 40, cu[0])

    # Foreshortened vertical copper handwheel (7x15 px at x=40..46, y=9..23) with open spoke windows
    wheel_rows = {
        9:  [(42, 0), (43, 0), (44, 0)],
        10: [(41, 0), (42, 5), (43, 5), (44, 4), (45, 0)],
        11: [(40, 0), (41, 5), (42, 4), (43, 0), (44, 3), (45, 2), (46, 0)],
        12: [(40, 0), (41, 5), (42, 0), (43, -1), (44, 0), (45, 3), (46, 0)],
        13: [(40, 0), (41, 4), (42, 0), (43, -1), (44, 0), (45, 2), (46, 0)],
        14: [(40, 0), (41, 4), (42, 3), (43, 0), (44, 3), (45, 2), (46, 0)],
        15: [(40, 0), (41, 4), (42, 4), (43, 5), (44, 4), (45, 2), (46, 0)],
        16: [(40, 0), (41, 4), (42, 3), (43, 4), (44, 5), (45, 3), (46, 0)],
        17: [(40, 0), (41, 3), (42, 2), (43, 1), (44, 2), (45, 1), (46, 0)],
        18: [(40, 0), (41, 3), (42, 2), (43, 0), (44, 2), (45, 1), (46, 0)],
        19: [(40, 0), (41, 3), (42, 0), (43, -1), (44, 0), (45, 1), (46, 0)],
        20: [(40, 0), (41, 2), (42, 0), (43, -1), (44, 0), (45, 1), (46, 0)],
        21: [(40, 0), (41, 2), (42, 2), (43, 0), (44, 1), (45, 1), (46, 0)],
        22: [(41, 0), (42, 2), (43, 2), (44, 1), (45, 0)],
        23: [(42, 0), (43, 0), (44, 0)],
    }
    for wy, entries in wheel_rows.items():
        for wx, shade in entries:
            if shade == -1:
                put_px(img, wx, wy, TRANSPARENT)
            else:
                put_px(img, wx, wy, cu[shade])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Ensure ImageDraw is referenced cleanly alongside explicit pixel operations
    _ = ImageDraw

    sprites = [
        ("fa-dwarven-lifting-stone", (32, 32), draw_lifting_stone()),
        ("fa-dwarven-great-padlock", (32, 32), draw_great_padlock()),
        ("fa-dwarven-forge-radiator", (48, 32), draw_forge_radiator()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()