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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for shades in PAL.values() for (r, g, b, _) in shades}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_border(mask: list[list[bool]], x: int, y: int, w: int, h: int) -> bool:
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def rot_ellipse_val(
    px: float, py: float, cx: float, cy: float, a: float, b: float, deg: float
) -> tuple[float, float, float]:
    rad = math.radians(deg)
    dx = px - cx
    dy = py - cy
    ux = dx * math.cos(rad) + dy * math.sin(rad)
    uy = -dx * math.sin(rad) + dy * math.cos(rad)
    return (ux / a) ** 2 + (uy / b) ** 2, ux, uy


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_copper_bubble_cap() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    orange = PAL["orange"]
    green = PAL["green"]
    midori = PAL["midori"]

    # 1. Ground contact shadow
    for y in range(25, 31):
        for x in range(4, 28):
            d_outer = ((x - 15.5) / 11.4) ** 2 + ((y - 27.7) / 2.6) ** 2
            if d_outer <= 1.0:
                d_inner = ((x - 15.5) / 8.8) ** 2 + ((y - 27.4) / 1.8) ** 2
                put(img, x, y, kuro[0] if d_inner <= 1.0 else asphalt[0])

    # 2. Cast-iron side handles (lug ears)
    left_ear = [
        (3, 18, kuro[0]), (4, 18, kuro[0]),
        (2, 19, kuro[0]), (3, 19, kuro[4]), (4, 19, kuro[3]),
        (2, 20, kuro[0]), (4, 20, kuro[1]),
        (2, 21, kuro[0]), (3, 21, kuro[2]), (4, 21, kuro[1]),
        (3, 22, kuro[0]), (4, 22, kuro[0]),
    ]
    right_ear = [
        (27, 18, kuro[0]), (28, 18, kuro[0]),
        (27, 19, kuro[2]), (28, 19, kuro[3]), (29, 19, kuro[0]),
        (27, 20, kuro[1]), (29, 20, kuro[0]),
        (27, 21, kuro[1]), (28, 21, kuro[1]), (29, 21, kuro[0]),
        (27, 22, kuro[0]), (28, 22, kuro[0]),
    ]
    for px, py, col in left_ear + right_ear:
        put(img, px, py, col)

    # 3. Squat black pot body & rim
    belly_hw = {
        15: 10.6,
        16: 10.5,
        17: 11.2,
        18: 11.8,
        19: 12.0,
        20: 12.0,
        21: 11.9,
        22: 11.6,
        23: 11.0,
        24: 10.2,
        25: 9.0,
        26: 7.5,
        27: 5.4,
        28: 3.0,
    }
    pot_mask = [[False] * w for _ in range(h)]
    rim_outer_mask = [[False] * w for _ in range(h)]
    mouth_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            in_rim = ((x - 15.5) / 11.2) ** 2 + ((y - 15.5) / 4.6) ** 2 <= 1.0
            in_mouth = ((x - 15.5) / 9.3) ** 2 + ((y - 15.2) / 3.4) ** 2 <= 1.0
            in_belly = (y in belly_hw) and (abs(x - 15.5) <= belly_hw[y])
            if in_rim or in_belly:
                pot_mask[y][x] = True
            if in_rim:
                rim_outer_mask[y][x] = True
            if in_mouth:
                mouth_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not pot_mask[y][x]:
                continue
            if is_border(pot_mask, x, y, w, h):
                put(img, x, y, kuro[0])
                continue

            if mouth_mask[y][x]:
                # Deep dark mouth interior (visible in front as a dark crescent)
                if y >= 15:
                    put(img, x, y, kuro[0])
                elif y == 14:
                    put(img, x, y, ink[0] if x < 18 else kuro[0])
                else:
                    put(img, x, y, kuro[1])
            elif rim_outer_mask[y][x]:
                # Rolled cast-iron pot lip in 3/4 view
                if y >= 18:
                    if x <= 12:
                        put(img, x, y, kuro[5])
                    elif x <= 17:
                        put(img, x, y, kuro[4])
                    elif x <= 21:
                        put(img, x, y, kuro[3])
                    else:
                        put(img, x, y, kuro[2])
                else:
                    put(img, x, y, kuro[3] if x < 14 else kuro[2])
            else:
                # Squat pot belly shading with top-left specular gleam & rim overhang shadow
                rim_bottom_y = 15.5 + 4.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.2) ** 2))
                if y <= rim_bottom_y + 1.1:
                    put(img, x, y, kuro[0] if x > 14 else kuro[1])
                else:
                    nx = (x - 15.5) / 11.8
                    ny = (y - 21.0) / 7.0
                    d_spec = math.hypot(nx + 0.44, ny + 0.22)
                    if d_spec < 0.18:
                        put(img, x, y, kuro[5])
                    elif d_spec < 0.38:
                        put(img, x, y, kuro[4])
                    elif d_spec < 0.70:
                        put(img, x, y, kuro[3])
                    elif d_spec < 1.06:
                        put(img, x, y, kuro[2])
                    else:
                        if x in (24, 25) and 20 <= y <= 23:
                            put(img, x, y, kuro[2])
                        else:
                            put(img, x, y, kuro[1])

    # 4. Single mound of pale green froth pushing up the left side of the lid
    # Stopped at y <= 15 across the mouth so y = 16..18 leaves a crisp dark crescent in front
    froth_spheres = [
        (11.4, 11.2, 4.6),
        (9.0, 10.1, 3.6),
        (7.3, 12.6, 2.5),
        (14.6, 12.1, 3.1),
        (17.0, 12.8, 2.1),
    ]
    froth_mask = [[False] * w for _ in range(h)]
    for y in range(5, 17):
        for x in range(4, 21):
            # Clip bottom cleanly to leave the front dark mouth crescent exposed
            max_y = 15 if 8 <= x <= 18 else 14
            if y > max_y:
                continue
            for cx, cy, r in froth_spheres:
                if (x - cx) ** 2 + (y - cy) ** 2 <= r ** 2:
                    froth_mask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not froth_mask[y][x]:
                continue
            if is_border(froth_mask, x, y, w, h):
                if y >= 15 and mouth_mask[y][x]:
                    put(img, x, y, green[1])
                else:
                    put(img, x, y, green[0])
                continue

            # Bubbly pale green froth shading
            d1 = math.hypot(x - 9.2, y - 9.4)
            d2 = math.hypot(x - 13.0, y - 11.2)
            d3 = math.hypot(x - 7.2, y - 12.2)
            d4 = math.hypot(x - 16.0, y - 12.5)

            if d1 < 1.3 or (x == 12 and y == 10):
                put(img, x, y, midori[7])
            elif d1 < 2.6 or d2 < 1.8 or d3 < 1.3 or d4 < 1.1:
                put(img, x, y, green[5])
            elif y >= 14 or x >= 16:
                put(img, x, y, green[3])
            else:
                put(img, x, y, green[4])

    # Internal subtle bubble contour accents inside the single froth mound
    for bx, by, bcol in [
        (10, 12, green[3]), (11, 13, green[3]), (14, 13, green[3]),
        (8, 11, green[4]), (12, 12, green[4]), (15, 14, green[2]),
    ]:
        if froth_mask[by][bx] and not is_border(froth_mask, bx, by, w, h):
            put(img, bx, by, bcol)

    # 5. Broad copper lid tipped sideways above the pot (tilted +26 deg)
    lid_deg = 26.0
    lid_cx, lid_cy = 18.8, 8.9
    flange_cx, flange_cy = 18.4, 9.9
    dome_cx, dome_cy = 19.1, 8.4

    lid_mask = [[False] * w for _ in range(h)]
    top_plate_mask = [[False] * w for _ in range(h)]
    dome_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            v_top, _, _ = rot_ellipse_val(x, y, lid_cx, lid_cy, 11.1, 4.5, lid_deg)
            v_flg, _, _ = rot_ellipse_val(x, y, flange_cx, flange_cy, 11.1, 4.5, lid_deg)
            v_dom, _, _ = rot_ellipse_val(x, y, dome_cx, dome_cy, 7.8, 3.0, lid_deg)
            if v_top <= 1.0 or v_flg <= 1.0:
                lid_mask[y][x] = True
            if v_top <= 1.0:
                top_plate_mask[y][x] = True
            if v_dom <= 1.0:
                dome_mask[y][x] = True

    # Cast shadow from tilted lid onto top edge of froth mound
    for y in range(1, h):
        for x in range(w - 1):
            if froth_mask[y][x] and not lid_mask[y][x]:
                if lid_mask[y - 1][x] or lid_mask[y - 1][x + 1]:
                    if not is_border(froth_mask, x, y, w, h):
                        put(img, x, y, green[2] if x > 12 else green[3])

    for y in range(h):
        for x in range(w):
            if not lid_mask[y][x]:
                continue
            if is_border(lid_mask, x, y, w, h):
                put(img, x, y, orange[0])
                continue

            _, ux, uy = rot_ellipse_val(x, y, lid_cx, lid_cy, 11.1, 4.5, lid_deg)
            if not top_plate_mask[y][x]:
                # Visible 3D rim thickness along tilted front edge
                put(img, x, y, orange[3] if ux < -1.0 else (orange[2] if ux < 5.0 else orange[1]))
            elif dome_mask[y][x]:
                if is_border(dome_mask, x, y, w, h):
                    put(img, x, y, orange[2] if uy < 0 else orange[4])
                else:
                    # Curved metallic copper dome gleam
                    gleam = ux + 0.5 * uy
                    if -6.0 <= gleam <= -2.5:
                        put(img, x, y, orange[5])
                    elif -7.8 <= gleam <= 1.0:
                        put(img, x, y, orange[4])
                    elif gleam <= 4.5:
                        put(img, x, y, orange[3])
                    else:
                        put(img, x, y, orange[2])
            else:
                # Broad flat brim of tilted copper lid
                if ux < -4.5:
                    put(img, x, y, orange[5] if uy < 1.0 else orange[4])
                elif ux < 1.5:
                    put(img, x, y, orange[4] if uy > 1.5 else orange[3])
                elif ux < 6.5:
                    put(img, x, y, orange[2])
                else:
                    put(img, x, y, orange[1])

    # Small arched copper knob handle centered on the tilted lid dome
    knob_pixels = [
        (19, 5, orange[0]), (20, 5, orange[0]), (21, 5, orange[0]),
        (18, 6, orange[0]), (19, 6, orange[5]), (20, 6, orange[5]), (21, 6, orange[3]), (22, 6, orange[0]),
        (18, 7, orange[0]), (19, 7, orange[3]), (20, 7, orange[1]), (21, 7, orange[2]), (22, 7, orange[0]),
        (20, 8, orange[0]), (21, 8, orange[0]),
    ]
    for kx, ky, kcol in knob_pixels:
        put(img, kx, ky, kcol)

    return img


def draw_reagent_bottle_boot() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    coolwhite = PAL["coolwhite"]

    # 1. Ground contact shadow under cork boot
    for y in range(28, 31):
        for x in range(3, 29):
            if (y == 30 and (x <= 5 or x >= 26)):
                continue
            if y == 29 and 6 <= x <= 25:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, asphalt[0])

    # 2. Flat disk-shaped blue bottle geometry (swept 3D upright disk)
    # Back disk centered at (15.5, 14.0), front disk centered at (15.5, 17.2) -> 3.2px top thickness plane
    r_disk = 7.6
    cy_back = 14.0
    cy_front = 17.2
    bottle_mask = [[False] * w for _ in range(h)]
    front_face_mask = [[False] * w for _ in range(h)]

    for y in range(6, 26):
        for x in range(7, 25):
            in_back = (x - 15.5) ** 2 + (y - cy_back) ** 2 <= r_disk ** 2
            in_front = (x - 15.5) ** 2 + (y - cy_front) ** 2 <= r_disk ** 2
            in_bridge = (cy_back <= y <= cy_front) and (abs(x - 15.5) <= r_disk)
            if in_back or in_front or in_bridge:
                bottle_mask[y][x] = True
            if in_front:
                front_face_mask[y][x] = True

    # 3. Thick U-shaped cork block cradling the upright disk bottle
    cork_mask = [[False] * w for _ in range(h)]
    cork_top_mask = [[False] * w for _ in range(h)]
    for y in range(15, 30):
        for x in range(2, 30):
            # Rounded bottom outer corners of cork block
            if y == 29 and (x <= 3 or x >= 28):
                continue
            if y == 28 and (x == 2 or x == 29):
                continue
            if bottle_mask[y][x]:
                continue
            # Cut out the center opening above the bottle's bottom cradle
            if 8 <= x <= 23 and y < 18:
                continue
            cork_mask[y][x] = True
            if 15 <= y <= 17 and (x <= 7 or x >= 24):
                cork_top_mask[y][x] = True

    # Draw cork block with top planes, bevels, and speckled cork texture
    rng = random.Random(2026)
    for y in range(h):
        for x in range(w):
            if not cork_mask[y][x]:
                continue
            if is_border(cork_mask, x, y, w, h):
                put(img, x, y, cedar[0])
                continue

            if cork_top_mask[y][x]:
                # Visible 3/4 top plane of left & right U-arms
                if x <= 7:
                    put(img, x, y, cedar[6] if y == 17 or x <= 4 else cedar[5])
                else:
                    put(img, x, y, cedar[5] if y == 17 or x <= 26 else cedar[4])
            else:
                # Inner U-cradle top bevel right under the disk bottle
                if y >= 21 and bottle_mask[y - 1][x]:
                    put(img, x, y, cedar[5] if x < 16 else cedar[4])
                    continue

                # Front face volume shading (top-left light to bottom-right shadow)
                if x <= 7:
                    base_idx = 4 if y <= 24 else 3
                elif x <= 16:
                    base_idx = 4 if y <= 25 else 3
                elif x <= 23:
                    base_idx = 3 if y <= 26 else 2
                else:
                    base_idx = 2 if y <= 25 else 1

                if y == 18 and (x <= 6 or 25 <= x <= 28):
                    # Crisp front-top bevel highlight under top plane
                    put(img, x, y, cedar[5] if x <= 6 else cedar[4])
                else:
                    roll = rng.random()
                    if roll < 0.16:
                        idx = max(1, base_idx - 1)
                    elif roll < 0.28:
                        idx = min(5, base_idx + 1)
                    else:
                        idx = base_idx
                    put(img, x, y, cedar[idx])

    # 4. Render flat disk-shaped blue bottle (top thickness plane + front face)
    for y in range(h):
        for x in range(w):
            if not bottle_mask[y][x]:
                continue
            if is_border(bottle_mask, x, y, w, h):
                put(img, x, y, blue[0])
                continue

            if not front_face_mask[y][x]:
                # Curved 3/4 top shoulder thickness plane of the flat disk
                if x <= 13:
                    put(img, x, y, blue[5])
                elif x <= 18:
                    put(img, x, y, blue[4])
                else:
                    put(img, x, y, blue[3])
            else:
                # Crisp rim highlight separating top thickness plane from circular front face
                if not front_face_mask[y - 1][x]:
                    put(img, x, y, blue[5] if x <= 16 else blue[4])
                    continue

                nx = (x - 15.5) / r_disk
                ny = (y - cy_front) / r_disk
                d_glow = math.hypot(nx + 0.36, ny + 0.36)
                if d_glow < 0.22:
                    put(img, x, y, blue[5])
                elif d_glow < 0.52:
                    put(img, x, y, blue[4])
                elif d_glow < 0.92:
                    put(img, x, y, blue[3])
                elif d_glow < 1.24:
                    put(img, x, y, blue[2])
                else:
                    # Subtle bottom-left glass refraction bounce
                    if x <= 14 and y >= 22:
                        put(img, x, y, blue[3])
                    else:
                        put(img, x, y, blue[1])

    # 5. Clear strip of glass across the front of the blue disk bottle
    for y in range(15, 20):
        for x in range(9, 23):
            if not front_face_mask[y][x] or is_border(bottle_mask, x, y, w, h):
                continue
            if y == 15:
                put(img, x, y, glass[0])
            elif y == 19:
                put(img, x, y, glass[0] if x >= 18 else blue[1])
            else:
                # Translucent clear glass strip with meniscus & diagonal specular glints
                if (x - (y - 16) in (10, 11)) or (x - (y - 16) == 16 and y <= 17):
                    put(img, x, y, coolwhite[5] if x <= 12 else glass[6])
                elif x <= 15:
                    put(img, x, y, glass[6] if y == 16 else glass[5])
                elif x <= 19:
                    put(img, x, y, glass[5] if y == 16 else glass[4])
                else:
                    put(img, x, y, glass[3] if y == 16 else glass[2])

    # 6. Short bottle neck collar & short square stopper above in 3/4 view
    # Neck collar (y = 7..8, x = 13..18)
    for y in (7, 8):
        for x in range(13, 19):
            if x in (13, 18):
                put(img, x, y, blue[0])
            elif x == 14:
                put(img, x, y, blue[5])
            elif x in (15, 16):
                put(img, x, y, blue[4] if y == 7 else blue[3])
            else:
                put(img, x, y, blue[2])

    # Short square ground-glass stopper (x = 12..19, y = 1..6)
    # Top plane: y = 1..3 (foreshortened square); Front face: y = 4..6
    for x in range(13, 19):
        put(img, x, 1, coolwhite[0])
    for y in (2, 3):
        put(img, 12, y, coolwhite[0])
        put(img, 19, y, coolwhite[0])
        for x in range(13, 19):
            if y == 2:
                put(img, x, y, coolwhite[5] if x <= 17 else coolwhite[4])
            else:
                put(img, x, y, coolwhite[5] if x <= 15 else coolwhite[4])
    for y in (4, 5):
        put(img, 12, y, coolwhite[0])
        put(img, 19, y, coolwhite[0])
        for x in range(13, 19):
            if x <= 14:
                put(img, x, y, coolwhite[3])
            elif x <= 16:
                put(img, x, y, coolwhite[2])
            else:
                put(img, x, y, coolwhite[1])
    for x in range(12, 20):
        put(img, x, 6, coolwhite[0])

    return img


def draw_broad_petal(
    img: Image.Image,
    x0: float,
    y0: float,
    length: float,
    angle_deg: float,
    half_w_tip: float,
    lit_boost: int,
) -> None:
    w, h = img.size
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    navy = PAL["navy"]
    white = PAL["white"]

    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    petal_mask = [[False] * w for _ in range(h)]
    petal_uv = [[(0.0, 0.0)] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = x - x0
            dy = y - y0
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if -0.4 <= u <= length:
                t = max(0.0, min(1.0, u / length))
                # Narrow throat expanding into a broad rounded violet petal lobe
                hw = half_w_tip * math.sin(math.pi * (t ** 1.25)) + 0.85 * (1.0 - t)
                if abs(v) <= hw:
                    petal_mask[y][x] = True
                    petal_uv[y][x] = (t, v / max(0.5, hw))

    for y in range(h):
        for x in range(w):
            if not petal_mask[y][x]:
                continue
            t, vn = petal_uv[y][x]
            if is_border(petal_mask, x, y, w, h):
                # Blend base softly into dark sack opening while outlining outer petal lobes cleanly
                put(img, x, y, ink[1] if x <= 19 else ink[0])
                continue

            if t < 0.25:
                put(img, x, y, ink[1] if vn > 0.1 else rooftile[1])
            elif t < 0.48 and abs(vn) < 0.28:
                # Warm purple inner petal vein
                put(img, x, y, rooftile[1])
            else:
                # Broad violet petal top surface lit from top-left
                score = t * 1.4 - vn * 0.45 + lit_boost * 0.18
                if score > 1.28:
                    put(img, x, y, white[2])
                elif score > 0.92:
                    put(img, x, y, navy[5])
                elif score > 0.56:
                    put(img, x, y, navy[4])
                else:
                    put(img, x, y, navy[3])


def draw_violet_petal_sack() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    cream = PAL["cream"]

    # 1. Ground contact shadow beneath lying sack and lower petals
    for x in range(3, 29):
        if 4 <= x <= 27:
            put(img, x, 14, asphalt[0])
        if 6 <= x <= 25:
            put(img, x, 15, asphalt[0] if x < 19 else ink[0])
        if 4 <= x <= 19:
            put(img, x, 13, asphalt[0])

    # 2. Pale linen sack lying on its side (x = 1..15, y = 2..13)
    sack_mask = [[False] * w for _ in range(h)]
    for x in range(1, 16):
        if x == 1:
            ys = [4, 5, 10, 11]
        elif x == 2:
            ys = list(range(3, 13))
        elif x in (3, 4):
            ys = list(range(3, 14))
        elif 5 <= x <= 12:
            ys = list(range(2, 14))
        else:
            ys = list(range(3, 14))
        for y in ys:
            sack_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not sack_mask[y][x]:
                continue
            if is_border(sack_mask, x, y, w, h):
                put(img, x, y, cream[0])
                continue

            # 3/4 top plane (y = 3..7) above curved shaded front side (y = 8..12)
            if y <= 4:
                put(img, x, y, cream[6] if 5 <= x <= 12 else cream[5])
            elif y <= 6:
                if (x in (7, 8) and y == 6) or (x == 11 and y == 5):
                    put(img, x, y, cream[4])
                else:
                    put(img, x, y, cream[6] if 6 <= x <= 10 and y == 5 else cream[5])
            elif y == 7:
                put(img, x, y, cream[4])
            elif y <= 9:
                put(img, x, y, cream[3])
            elif y <= 11:
                put(img, x, y, cream[2])
            else:
                put(img, x, y, cream[1])

    # Sewn corner tension pleats on left end of sack
    for px, py, pcol in [
        (3, 5, cream[3]), (4, 6, cream[3]),
        (3, 10, cream[1]), (4, 9, cream[2]), (5, 9, cream[2]),
        (14, 5, cream[3]), (14, 8, cream[2]), (14, 10, cream[1]),
    ]:
        if sack_mask[py][px] and not is_border(sack_mask, px, py, w, h):
            put(img, px, py, pcol)

    # 3. Rolled-back linen cuff & dark mouth opening (x = 14..21, y = 1..14)
    cuff_mask = [[False] * w for _ in range(h)]
    mouth_mask = [[False] * w for _ in range(h)]
    for y in range(1, 15):
        for x in range(14, 22):
            in_back_ring = ((x - 17.9) / 3.2) ** 2 + ((y - 7.5) / 6.3) ** 2 <= 1.0
            in_front_roll = ((x - 16.3) / 2.2) ** 2 + ((y - 7.5) / 6.3) ** 2 <= 1.0
            in_opening = ((x - 18.8) / 2.0) ** 2 + ((y - 7.5) / 4.5) ** 2 <= 1.0
            if in_back_ring or in_front_roll:
                cuff_mask[y][x] = True
            if in_opening and x >= 17:
                mouth_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not cuff_mask[y][x]:
                continue
            if mouth_mask[y][x]:
                # Dark hollow sack opening clearly visible behind/left of petals
                if x == 20 or y in (3, 12):
                    put(img, x, y, ink[1])
                elif x == 17:
                    put(img, x, y, kuro[0])
                else:
                    put(img, x, y, ink[0])
                continue

            if is_border(cuff_mask, x, y, w, h):
                # Left tuck crease separating rolled cuff from sack body
                if x <= 15 and 4 <= y <= 11:
                    put(img, x, y, cream[1] if y <= 6 else cream[0])
                else:
                    put(img, x, y, cream[0])
                continue

            # Plump rolled-back linen cuff shading
            if y <= 3:
                put(img, x, y, cream[6] if x <= 18 else cream[4])
            elif y <= 5:
                put(img, x, y, cream[6] if x == 16 else cream[5])
            elif y <= 8:
                put(img, x, y, cream[4] if x <= 16 else cream[3])
            elif y <= 11:
                put(img, x, y, cream[3] if x == 15 else cream[2])
            else:
                put(img, x, y, cream[1])

    # Subtle roll-over fold detail on the turned cuff
    put(img, 17, 2, cream[4])
    put(img, 16, 7, cream[3])
    put(img, 16, 11, cream[1])

    # 4. Fan of 4 broad overlapping violet petals spreading beyond the dark opening
    # Drawn back-to-front starting at x = 19.2 so x = 17..19 keeps the dark opening visible
    draw_broad_petal(img, 19.2, 6.0, 8.8, -26.0, 2.4, lit_boost=0)
    draw_broad_petal(img, 19.2, 9.4, 9.2, 24.0, 2.5, lit_boost=-1)
    draw_broad_petal(img, 19.4, 6.8, 10.8, -9.0, 2.7, lit_boost=1)
    draw_broad_petal(img, 19.4, 8.2, 10.4, 10.0, 2.7, lit_boost=1)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-bubble-cap", (32, 32), draw_copper_bubble_cap()),
        ("fa-reagent-bottle-boot", (32, 32), draw_reagent_bottle_boot()),
        ("fa-violet-petal-sack", (32, 16), draw_violet_petal_sack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()