import math
import os
from pathlib import Path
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


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_sycamore_seed_seesaw() -> Image.Image:
    """48x16 px: Two broad maple/sycamore seed wings make opposite seats on a twig beam
    balanced across a round chestnut pivot set into the ground."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    soil = PAL["soil"]
    moss = PAL["moss"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]

    # 1. Opaque ground contact shadows (left lowered wing, center chestnut base, right raised wing)
    hspan(img, 3, 15, 13, asphalt[1])
    hspan(img, 4, 14, 14, asphalt[0])
    put(img, 3, 14, asphalt[1])
    put(img, 15, 14, asphalt[1])

    hspan(img, 17, 30, 14, asphalt[1])
    hspan(img, 19, 28, 14, asphalt[0])
    hspan(img, 19, 28, 15, asphalt[1])
    hspan(img, 21, 26, 15, asphalt[0])

    # Cast shadow on ground beneath the raised right seed-wing seat
    hspan(img, 34, 44, 13, asphalt[1])
    hspan(img, 36, 42, 13, asphalt[0])
    hspan(img, 35, 43, 14, asphalt[1])
    hspan(img, 37, 41, 14, asphalt[0])

    # 2. Earthen ground socket around the base of the chestnut pivot
    hspan(img, 18, 29, 12, soil[0])
    hspan(img, 18, 29, 13, soil[1])
    hspan(img, 19, 28, 14, soil[0])
    # Lit top-left soil clods and tiny moss tuft
    put(img, 19, 12, soil[3])
    put(img, 20, 12, soil[4])
    put(img, 19, 13, soil[2])
    put(img, 20, 13, soil[3])
    put(img, 27, 13, soil[1])
    put(img, 28, 13, soil[0])
    # Tiny moss tuft anchoring the pivot socket
    put(img, 18, 12, moss[0])
    put(img, 18, 13, moss[2])
    put(img, 17, 13, moss[0])
    put(img, 29, 13, moss[1])

    # 3. Round chestnut pivot set into the ground (x=19..28, y=6..13)
    chestnut_rows = {
        6: (21, 26),
        7: (20, 27),
        8: (19, 28),
        9: (19, 28),
        10: (19, 28),
        11: (19, 28),
        12: (20, 27),
        13: (21, 26),
    }
    chestnut_mask = set()
    for y, (x1, x2) in chestnut_rows.items():
        for x in range(x1, x2 + 1):
            chestnut_mask.add((x, y))

    for (x, y) in chestnut_mask:
        is_border = any(
            (x + dx, y + dy) not in chestnut_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, darkwood[0])
        else:
            # 3D sphere shading from top-left + pale basal hilum scar at y=11..12
            nx = (x - 23.5) / 4.5
            ny = (y - 9.5) / 3.8
            light = -0.65 * nx - 0.65 * ny + 0.35
            if y >= 11 and 21 <= x <= 25:
                # Pale buff chestnut hilum patch near base
                put(img, x, y, cedar[5] if x <= 22 else (cedar[4] if x <= 24 else cedar[2]))
            elif light > 0.55:
                put(img, x, y, floorwood[4])
            elif light > 0.25:
                put(img, x, y, floorwood[3])
            elif light > 0.0:
                put(img, x, y, floorwood[2])
            elif light > -0.25:
                put(img, x, y, floorwood[1])
            else:
                put(img, x, y, darkwood[2])

    # Glossy chestnut specular glint on top-left dome
    put(img, 21, 8, cream[5])
    put(img, 22, 8, floorwood[5])
    put(img, 21, 9, floorwood[5])

    # 4. Twig beam balanced across the chestnut pivot (tilted slightly: left low, right high)
    # Runs from x=13 (y=7..10) up across chestnut crown x=23..24 (y=5..8) to x=34 (y=3..6)
    for x in range(13, 35):
        if x <= 17:
            ty = 7
        elif x <= 22:
            ty = 6
        elif x <= 27:
            ty = 5
        elif x <= 31:
            ty = 4
        else:
            ty = 3

        put(img, x, ty, wood[0])  # top dark bark outline
        # Top plane of twig beam (clearly visible lit bark)
        top_col = wood[6] if (x % 4 != 0 and x < 29) else wood[5]
        put(img, x, ty + 1, top_col)
        # Front face of twig beam (bark texture & depth)
        front_col = wood[4] if (x % 3 == 1 and x < 26) else (wood[3] if x < 30 else wood[2])
        put(img, x, ty + 2, front_col)
        put(img, x, ty + 3, wood[0])  # bottom dark bark outline

    # Small twig knot/offshoot stub on the beam for natural character
    put(img, 19, 4, wood[0])
    put(img, 20, 4, wood[0])
    put(img, 19, 5, wood[5])
    put(img, 20, 5, wood[4])

    # Natural fiber/vine saddle binding balancing the beam over the chestnut crown
    for bx in (23, 24):
        put(img, bx, 5, cedar[0])
        put(img, bx, 6, straw[4] if bx == 23 else straw[3])
        put(img, bx, 7, straw[3] if bx == 23 else straw[2])
        put(img, bx, 8, straw[1])
        put(img, bx, 9, cedar[0])

    # 5. Left Broad Maple/Sycamore Seed Wing Seat (x=1..16, y=5..13, lowered position)
    left_wing_rows = {
        5: (4, 11),
        6: (2, 14),
        7: (1, 16),
        8: (1, 16),
        9: (1, 16),
        10: (1, 15),
        11: (2, 14),
        12: (2, 13),
        13: (4, 11),
    }
    left_mask = set()
    for y, (x1, x2) in left_wing_rows.items():
        for x in range(x1, x2 + 1):
            left_mask.add((x, y))

    for (x, y) in left_mask:
        is_border = any(
            (x + dx, y + dy) not in left_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, cedar[0])
        elif x >= 12 and 7 <= y <= 11:
            # Plump seed nut / pericarp joining the twig beam
            if y == 7 or (y == 8 and x <= 14):
                put(img, x, y, cedar[5])
            elif y <= 9:
                put(img, x, y, cedar[4])
            elif y == 10:
                put(img, x, y, cedar[2])
            else:
                put(img, x, y, cedar[1])
        elif y == 6:
            # Thickened rigid leading rib along upper-back edge of samara
            put(img, x, y, cream[4] if x <= 8 else straw[4])
        elif 7 <= y <= 10:
            # Broad cupped papery top seat plane (4px tall)
            in_hollow = (4 <= x <= 10 and 8 <= y <= 9)
            put(img, x, y, straw[3] if in_hollow else straw[4])
        else:
            # Front 3D thickness / lower curled margin (y=11..12)
            put(img, x, y, cedar[3] if x <= 7 and y == 11 else cedar[2])

    # Delicate fan venation lines across the left wing top plane + seed nut highlight
    put(img, 13, 8, cream[4])
    put(img, 12, 9, cedar[2])
    for vx, vy in ((11, 8), (9, 7), (7, 7), (5, 8), (10, 9), (8, 9), (6, 10), (4, 9)):
        put(img, vx, vy, cedar[4])
    put(img, 3, 7, cream[4])
    put(img, 4, 7, cream[4])

    # 6. Right Broad Maple/Sycamore Seed Wing Seat (x=31..46, y=1..10, raised position)
    right_wing_rows = {
        1: (37, 43),
        2: (34, 45),
        3: (32, 46),
        4: (31, 46),
        5: (31, 46),
        6: (32, 46),
        7: (33, 46),
        8: (34, 45),
        9: (35, 44),
        10: (37, 43),
    }
    right_mask = set()
    for y, (x1, x2) in right_wing_rows.items():
        for x in range(x1, x2 + 1):
            right_mask.add((x, y))

    for (x, y) in right_mask:
        is_border = any(
            (x + dx, y + dy) not in right_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, cedar[0])
        elif x <= 35 and 3 <= y <= 7:
            # Plump seed nut / pericarp attached to the right end of twig beam
            if y <= 4 and x <= 34:
                put(img, x, y, cream[4] if x == 33 and y == 4 else cedar[5])
            elif y <= 5:
                put(img, x, y, cedar[4])
            elif y == 6:
                put(img, x, y, cedar[3])
            else:
                put(img, x, y, cedar[2])
        elif y == 2 or (y == 3 and x >= 37):
            # Thickened leading rib along the back/top edge
            put(img, x, y, cream[4] if x <= 41 else straw[4])
        elif 3 <= y <= 7:
            # Broad cupped papery top seat plane (5px tall)
            in_hollow = (37 <= x <= 43 and 5 <= y <= 6)
            put(img, x, y, straw[3] if in_hollow else (straw[4] if x <= 43 else cedar[4]))
        else:
            # Front 3D thickness / lower wing face (y=8..9), shaded slightly darker on right
            put(img, x, y, cedar[3] if (y == 8 and x <= 40) else (cedar[2] if x <= 42 else cedar[1]))

    # Delicate radiating fan veins across the right wing top plane
    put(img, 35, 5, cedar[2])
    for vx, vy in ((36, 4), (38, 4), (40, 4), (42, 5), (37, 6), (39, 6), (41, 7), (43, 6)):
        put(img, vx, vy, cedar[4])

    # Ensure no stray transparent holes inside silhouette
    _ = draw
    return img


def draw_raspberry_tea_caddy() -> Image.Image:
    """32x32 px: A hollow raspberry-red caddy has large rounded lobes,
    a dark open mouth and a green leaf lid leaning against its base."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    red = PAL["red"]
    pink = PAL["pink"]
    foliage = PAL["foliage"]
    straw = PAL["straw"]

    # 1. Ground contact shadow beneath both caddy and leaning leaf lid
    for y in range(26, 31):
        for x in range(3, 30):
            # Caddy shadow ellipse centered (12.5, 27.5), rx=9.5, ry=2.2
            d_caddy = ((x - 12.5) / 9.5) ** 2 + ((y - 27.6) / 2.2) ** 2
            # Lid base shadow ellipse centered (24.0, 28.5), rx=5.5, ry=1.8
            d_lid = ((x - 24.0) / 5.5) ** 2 + ((y - 28.5) / 1.8) ** 2
            d = min(d_caddy, d_lid)
            if d <= 0.62:
                put(img, x, y, asphalt[0])
            elif d <= 1.0:
                put(img, x, y, asphalt[1])

    # 2. Inner berry core fill to keep crevices between drupelets opaque dark red
    for y in range(5, 27):
        for x in range(4, 22):
            if ((x - 12.5) / 8.2) ** 2 + ((y - 16.0) / 10.5) ** 2 <= 1.0:
                put(img, x, y, red[0])

    def paint_lobe(cx: float, cy: float, rx: float, ry: float, global_bias: float = 0.0) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        mask = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    mask.add((x, y))

        for (x, y) in mask:
            is_border = any(
                (x + dx, y + dy) not in mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                put(img, x, y, red[0])
            else:
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                local_l = -0.58 * nx - 0.58 * ny + 0.57 * nz
                # Global caddy illumination from top-left
                gx = (x - 12.5) / 10.0
                gy = (y - 15.0) / 12.5
                global_l = -0.55 * gx - 0.45 * gy
                b = 0.62 * local_l + 0.38 * global_l + global_bias

                if b > 0.66:
                    col = pink[4]
                elif b > 0.44:
                    col = pink[3]
                elif b > 0.24:
                    col = red[3]
                elif b > 0.04:
                    col = pink[2] if (x + y) % 2 == 0 and gx < 0.1 else red[2]
                elif b > -0.20:
                    col = red[2]
                else:
                    col = red[1]
                put(img, x, y, col)

    # Back rim lobes behind the open mouth (top plane far edge)
    back_rim_lobes = [
        (6.0, 6.8, 2.7, 2.5, 0.05),
        (19.0, 6.8, 2.7, 2.5, -0.05),
        (8.8, 5.2, 2.8, 2.5, 0.10),
        (16.2, 5.2, 2.8, 2.5, 0.00),
        (12.5, 4.7, 2.9, 2.5, 0.08),
    ]
    for params in back_rim_lobes:
        paint_lobe(*params)

    # Recessed dark open mouth at top plane (centered at 12.5, 7.6)
    for y in range(4, 12):
        for x in range(5, 21):
            d_outer = ((x - 12.5) / 6.6) ** 2 + ((y - 7.6) / 3.1) ** 2
            d_inner = ((x - 12.5) / 5.3) ** 2 + ((y - 7.6) / 2.1) ** 2
            if d_inner <= 1.0:
                # Deep hollow interior: darkest under upper-left overhanging rim, subtle berry wall lower-right
                if y <= 7 or x <= 10:
                    put(img, x, y, ink[0])
                elif y == 8 and x <= 14:
                    put(img, x, y, red[0])
                else:
                    put(img, x, y, red[1] if (x >= 14 and y >= 8) else red[0])
            elif d_outer <= 1.0:
                # Thick sculpted berry mouth rim
                if d_outer > 0.84 and y <= 6:
                    put(img, x, y, red[0])
                elif y >= 9:
                    put(img, x, y, pink[3] if x <= 13 else red[3])
                elif x <= 11:
                    put(img, x, y, red[3])
                else:
                    put(img, x, y, red[2])

    # Tier 4 (Base ring of large rounded drupelet lobes, y ~ 23..28)
    tier4 = [
        (5.6, 23.6, 2.9, 2.8, -0.05),
        (19.4, 23.6, 2.9, 2.8, -0.18),
        (9.2, 25.0, 3.1, 2.8, -0.04),
        (15.8, 25.0, 3.1, 2.8, -0.16),
        (12.5, 25.4, 3.2, 2.8, -0.08),
    ]
    for params in tier4:
        paint_lobe(*params)

    # Tier 3 (Lower-mid belly lobes, y ~ 18..24)
    tier3 = [
        (4.8, 19.0, 3.0, 2.9, 0.02),
        (20.2, 19.0, 3.0, 2.9, -0.16),
        (8.0, 20.6, 3.2, 3.0, 0.02),
        (17.0, 20.6, 3.2, 3.0, -0.14),
        (12.5, 21.2, 3.3, 3.0, -0.04),
    ]
    for params in tier3:
        paint_lobe(*params)

    # Tier 2 (Plumpest mid-upper belly lobes, y ~ 13..19)
    tier2 = [
        (4.6, 14.0, 3.1, 3.0, 0.08),
        (20.4, 14.0, 3.1, 3.0, -0.12),
        (7.4, 15.6, 3.2, 3.1, 0.08),
        (17.6, 15.6, 3.2, 3.1, -0.10),
        (10.6, 16.4, 3.3, 3.1, 0.05),
        (14.4, 16.4, 3.3, 3.1, -0.04),
    ]
    for params in tier2:
        paint_lobe(*params)

    # Tier 1 (Front collar lobes framing the lower edge of the open mouth, y ~ 8..14)
    tier1 = [
        (5.2, 9.8, 2.9, 2.7, 0.12),
        (19.8, 9.8, 2.9, 2.7, -0.06),
        (8.4, 11.2, 3.1, 2.8, 0.12),
        (16.6, 11.2, 3.1, 2.8, -0.02),
        (12.5, 11.7, 3.2, 2.8, 0.08),
    ]
    for params in tier1:
        paint_lobe(*params)

    # Re-carve clean lower lip of dark open mouth so cavity reads razor-sharp
    hspan(img, 8, 17, 7, ink[0])
    hspan(img, 9, 16, 8, red[0])
    put(img, 14, 8, red[1])
    put(img, 15, 8, red[1])
    put(img, 8, 8, ink[0])
    hspan(img, 10, 15, 9, pink[3])
    put(img, 14, 9, red[3])
    put(img, 15, 9, red[3])

    # Cast shadow on lower-right caddy lobes right behind the leaning leaf lid
    for y in range(15, 28):
        for x in range(16, 23):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b) != (asphalt[0][:3]) and (r, g, b) != (asphalt[1][:3]):
                # Darken lobes tucked directly behind lid edge
                if x >= 18 or (x == 17 and 17 <= y <= 26):
                    put(img, x, y, red[0] if x >= 19 else red[1])

    # 3. Green Leaf Lid leaning diagonally against the lower-right base (x=18..30, y=14..29)
    # Rotated serrated leaf-cap disc with visible 3/4 rim thickness and central stem handle
    lid_mask = set()
    cx_l, cy_l = 24.0, 21.8
    cos_a = math.cos(-0.55)
    sin_a = math.sin(-0.55)
    for y in range(14, 30):
        for x in range(17, 31):
            dx = x - cx_l
            dy = y - cy_l
            # Rotate into leaning leaf coordinate frame (u across width, v along midrib)
            u = dx * cos_a - dy * sin_a
            v = dx * sin_a + dy * cos_a
            # Heart/berry-leaf taper toward bottom-right tip (v > 0) + serrated notches
            width_scale = 5.0 - 0.18 * v - 0.05 * (v * v) * (1.0 if v > 0 else 0.4)
            if width_scale > 0.8:
                serration = 0.45 * math.sin(v * 2.1) if abs(v) < 6.2 else 0.0
                norm = (abs(u) / (width_scale + serration)) ** 1.7 + (abs(v) / 7.2) ** 1.9
                if norm <= 1.0:
                    lid_mask.add((x, y))

    # Pointed leaf apex at bottom-right
    lid_mask.add((28, 27))
    lid_mask.add((28, 28))
    lid_mask.add((27, 28))

    for (x, y) in lid_mask:
        is_border = any(
            (x + dx, y + dy) not in lid_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, foliage[0])
        else:
            dx = x - cx_l
            dy = y - cy_l
            u = dx * cos_a - dy * sin_a
            v = dx * sin_a + dy * cos_a
            # Top-left rim thickness of the lid cap
            if v < -4.2 or (u < -2.6 and v < 1.5):
                put(img, x, y, foliage[6] if v < -4.5 else foliage[5])
            else:
                # 3/4 domed leaf surface shading (top-left bright, bottom-right shaded)
                light = -0.45 * (u / 4.5) - 0.55 * (v / 6.8)
                if light > 0.30:
                    put(img, x, y, foliage[5])
                elif light > 0.05:
                    put(img, x, y, foliage[4])
                elif light > -0.22:
                    put(img, x, y, foliage[3])
                else:
                    put(img, x, y, foliage[2] if u < 1.8 else foliage[1])

    # Central diagonal leaf midrib and lateral herringbone veins on the lid
    midrib = [(21, 16), (22, 17), (22, 18), (23, 19), (24, 21), (25, 22), (25, 23), (26, 24), (27, 26)]
    for mx, my in midrib:
        if (mx, my) in lid_mask:
            put(img, mx, my, foliage[6] if my <= 22 else foliage[5])

    side_veins = [
        (23, 17), (24, 17),
        (20, 19), (21, 19),
        (25, 20), (26, 20),
        (21, 22), (22, 22),
        (26, 23), (27, 23),
        (23, 25), (24, 25),
    ]
    for vx, vy in side_veins:
        if (vx, vy) in lid_mask:
            # Keep border dark outline intact
            if all((vx + dx, vy + dy) in lid_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                put(img, vx, vy, foliage[5] if vy <= 21 else foliage[4])

    # Little curved stem knob handle jutting out from center of the leaf lid (x=23..27, y=19..22)
    put(img, 24, 20, foliage[2])
    put(img, 25, 19, foliage[0])
    put(img, 26, 19, foliage[0])
    put(img, 27, 19, foliage[0])
    put(img, 24, 19, foliage[5])
    put(img, 25, 20, foliage[6])
    put(img, 26, 20, straw[4])
    put(img, 27, 20, foliage[0])
    put(img, 25, 21, foliage[0])
    put(img, 26, 21, foliage[0])

    return img


def draw_birch_button_scooter() -> Image.Image:
    """32x32 px: A narrow birch-bark scooter rests on two large red button wheels
    and a twig kickstand, with a forked handlebar rising above the front wheel."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    red = PAL["red"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    kinari = PAL["kinari"]

    # 1. Ground contact shadows under front wheel, deck, rear wheel, and foreground twig kickstand
    hspan(img, 2, 29, 28, asphalt[1])
    hspan(img, 4, 11, 28, asphalt[0])
    hspan(img, 20, 27, 28, asphalt[0])
    hspan(img, 3, 28, 29, asphalt[1])
    hspan(img, 5, 10, 29, asphalt[0])
    hspan(img, 21, 26, 29, asphalt[0])

    # Kickstand foreground shadow (x=11..16, y=29..30)
    hspan(img, 11, 16, 29, asphalt[0])
    hspan(img, 11, 15, 30, asphalt[1])
    put(img, 12, 30, asphalt[0])
    put(img, 13, 30, asphalt[0])

    def draw_button_wheel(x0: int, y0: int) -> None:
        """Draws a 10x10 front circular red button wheel with a 2px 3/4 back-top cylindrical tread,
        raised rim, recessed inner dish, 4 dark buttonholes, and wooden center axle pin."""
        # 10x10 circle template rows (0..9)
        row_spans = {
            0: (2, 7),
            1: (1, 8),
            2: (0, 9),
            3: (0, 9),
            4: (0, 9),
            5: (0, 9),
            6: (0, 9),
            7: (0, 9),
            8: (1, 8),
            9: (2, 7),
        }
        wheel_mask = set()
        for ry, (rx1, rx2) in row_spans.items():
            for rx in range(rx1, rx2 + 1):
                wheel_mask.add((rx, ry))

        # 3D cylindrical back-top tread shifted (+2, -1) and (+1, -1) for strict 3/4 perspective
        tread_mask = set()
        for (rx, ry) in wheel_mask:
            for ox, oy in ((1, -1), (2, -1), (2, 0)):
                tx, ty = x0 + rx + ox, y0 + ry + oy
                tread_mask.add((tx, ty))

        for (tx, ty) in tread_mask:
            is_b = any(
                (tx + dx, ty + dy) not in tread_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_b:
                put(img, tx, ty, red[0])
            else:
                # Top-left tread brighter, lower-right tread shaded
                rel = (tx - (x0 + 6)) + (ty - (y0 + 3))
                put(img, tx, ty, red[4] if rel < -2 else (red[3] if rel < 2 else red[1]))

        # Front 10x10 button face
        for (rx, ry) in wheel_mask:
            px_x, px_y = x0 + rx, y0 + ry
            is_b = any(
                (rx + dx, ry + dy) not in wheel_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_b:
                put(img, px_x, px_y, red[0])
            elif rx in (1, 8) or ry in (1, 8) or (rx in (2, 7) and ry in (2, 7)):
                # Raised outer button rim (lit from top-left)
                if rx + ry <= 5:
                    put(img, px_x, px_y, red[5])
                elif rx + ry <= 8:
                    put(img, px_x, px_y, red[4])
                elif rx + ry <= 11:
                    put(img, px_x, px_y, red[3])
                else:
                    put(img, px_x, px_y, red[1])
            else:
                # Recessed inner button dish (concave shading: inner top-left shadow -> lit lower-right basin)
                if rx == 2 or ry == 2:
                    put(img, px_x, px_y, red[2])
                elif rx + ry >= 11:
                    put(img, px_x, px_y, red[4])
                else:
                    put(img, px_x, px_y, red[3])

        # 4 unmistakable dark buttonholes at (3,3), (6,3), (3,6), (6,6)
        for hx, hy in ((3, 3), (6, 3), (3, 6), (6, 6)):
            put(img, x0 + hx, y0 + hy, red[0])

        # Central wooden twig axle tip / stitched hub at (4..5, 4..5)
        put(img, x0 + 4, y0 + 4, wood[6])
        put(img, x0 + 5, y0 + 4, wood[4])
        put(img, x0 + 4, y0 + 5, wood[4])
        put(img, x0 + 5, y0 + 5, wood[2])

    # 2. Rear button wheel (drawn before rear fender wrap; fender stays above buttonholes)
    draw_button_wheel(18, 19)

    # 3. Narrow Birch-Bark Scooter Deck & Wooden Spine (x=8..26, y=14..23)
    # Curved rear fender arching slightly over inner-top of rear wheel (x=19..25, y=16..19)
    # Horizontal narrow footboard (x=10..20, y=18..23) with visible 3/4 pale birch top plane
    # Front curved neck rising to steering stem (x=8..12, y=14..19)

    # Top outline of deck & fender
    for x, y in ((10, 15), (11, 16), (12, 17), (13, 17), (14, 17), (15, 17), (16, 17), (17, 17), (18, 17),
                 (19, 16), (20, 15), (21, 15), (22, 15), (23, 15), (24, 16), (25, 17)):
        put(img, x, y, kinari[0])

    # Visible 3/4 Top Plane of Birch-Bark Deck (3-4px tall creamy white paper bark!)
    deck_top_cols = {
        10: (16, 18),
        11: (17, 19),
        12: (18, 20),
        13: (18, 20),
        14: (18, 20),
        15: (18, 20),
        16: (18, 20),
        17: (18, 20),
        18: (18, 20),
        19: (17, 19),
        20: (16, 18),
        21: (16, 18),
        22: (16, 18),
        23: (16, 18),
        24: (17, 18),
    }
    for x, (y1, y2) in deck_top_cols.items():
        for y in range(y1, y2 + 1):
            if y == y1:
                put(img, x, y, white[6] if x <= 16 else white[5])
            elif y == y2:
                put(img, x, y, kinari[4] if x >= 17 else white[4])
            else:
                put(img, x, y, white[5])

    # Iconic dark horizontal birch-bark lenticel dashes on the top deck plane
    for lx, ly, lcol in (
        (13, 18, wood[1]), (14, 18, kinari[1]),
        (16, 20, kinari[1]), (17, 20, wood[1]),
        (11, 18, kinari[1]),
        (21, 17, wood[1]), (22, 17, kinari[1]),
    ):
        put(img, lx, ly, lcol)

    # Front Face of Birch Deck: warm inner orange-tan bark layer + dark twig spine underneath
    for x in range(11, 20):
        put(img, x, 21, cedar[4] if x <= 16 else cedar[3])  # inner tan birch bark edge
        put(img, x, 22, wood[3] if x <= 15 else wood[2])   # wooden structural spine
        put(img, x, 23, wood[0])                           # bottom dark wood outline

    # Front neck & rear fender lower inner-bark edges
    put(img, 10, 19, cedar[4])
    put(img, 10, 20, wood[0])
    put(img, 20, 19, cedar[3])
    put(img, 20, 20, wood[0])
    for x in range(21, 25):
        put(img, x, 19, wood[0])
    put(img, 25, 18, cedar[2])
    put(img, 25, 19, wood[0])

    # 4. Front Red Button Wheel (x=1..10, y=19..28 + 3D back-top tread)
    draw_button_wheel(1, 19)

    # 5. Forked Handlebar & Steering Fork Rising Above the Front Wheel (x=1..15, y=2..18)
    # Lower fork crown straddling the top 3D tread of the front wheel (y=14..18)
    # Far fork leg behind wheel tread (x=9..11, y=15..18)
    for y in range(15, 19):
        put(img, 9, y, wood[0])
        put(img, 10, y, wood[4] if y <= 16 else wood[3])
        put(img, 11, y, wood[0])

    # Near fork shoulder crowning top of front wheel (x=5..8, y=15..18) without blocking buttonholes
    for x, y, c in (
        (5, 17, wood[0]), (6, 16, wood[0]), (7, 15, wood[0]),
        (6, 17, wood[5]), (7, 16, wood[5]), (8, 15, wood[4]),
        (6, 18, wood[3]), (7, 17, wood[3]), (8, 16, wood[2]),
        (5, 18, wood[0]), (7, 18, wood[0]), (8, 17, wood[0]),
    ):
        put(img, x, y, c)

    # Pale birch-bark lashing collar joining steering stem & deck neck (x=7..11, y=13..15)
    hspan(img, 7, 11, 12, kinari[0])
    for y in (13, 14):
        put(img, 7, y, kinari[0])
        put(img, 8, y, white[6] if y == 13 else white[5])
        put(img, 9, y, white[5] if y == 13 else white[4])
        put(img, 10, y, kinari[3] if y == 13 else kinari[2])
        put(img, 11, y, kinari[0])
    put(img, 9, 14, wood[1])  # birch lenticel tick on collar
    hspan(img, 7, 11, 15, kinari[0])

    # Vertical wooden twig stem rising from collar to Y-fork split (x=7..10, y=9..12)
    for y in range(9, 12):
        put(img, 7, y, wood[0])
        put(img, 8, y, wood[6] if y == 9 else wood[5])
        put(img, 9, y, wood[3])
        put(img, 10, y, wood[0])

    # Y-Forked Handlebar spreading across 3/4 depth plane:
    # Far fork branch rising up-right from (8..9, 9) -> (11..12, 4)
    far_branch = [
        (8, 8, wood[0]), (9, 8, wood[5]), (10, 8, wood[3]), (11, 8, wood[0]),
        (9, 7, wood[0]), (10, 7, wood[5]), (11, 7, wood[3]), (12, 7, wood[0]),
        (9, 6, wood[0]), (10, 6, wood[5]), (11, 6, wood[3]), (12, 6, wood[0]),
        (10, 5, wood[0]), (11, 5, wood[5]), (12, 5, wood[3]), (13, 5, wood[0]),
        (10, 4, wood[0]), (11, 4, wood[5]), (12, 4, wood[4]), (13, 4, wood[0]),
    ]
    for bx, by, bc in far_branch:
        put(img, bx, by, bc)

    # Far handlebar grip (birch-wrapped horizontal/angled grip bar at x=11..15, y=2..4)
    hspan(img, 11, 15, 2, kinari[0])
    put(img, 10, 3, wood[0])
    put(img, 11, 3, wood[6])
    put(img, 12, 3, white[6])
    put(img, 13, 3, white[5])
    put(img, 14, 3, kinari[3])
    put(img, 15, 3, kinari[0])
    put(img, 12, 4, kinari[4])
    put(img, 13, 4, kinari[2])
    put(img, 14, 4, kinari[0])
    put(img, 15, 4, kinari[0])

    # Near fork branch angling up-left/forward from (7..8, 9) -> (4..5, 6)
    near_branch = [
        (6, 9, wood[0]), (7, 9, wood[5]), (8, 9, wood[4]),
        (5, 8, wood[0]), (6, 8, wood[6]), (7, 8, wood[4]), (8, 8, wood[0]),
        (4, 7, wood[0]), (5, 7, wood[6]), (6, 7, wood[4]), (7, 7, wood[0]),
    ]
    for bx, by, bc in near_branch:
        put(img, bx, by, bc)

    # Near handlebar grip (birch-wrapped foreground grip at x=1..5, y=5..8)
    hspan(img, 1, 5, 5, kinari[0])
    put(img, 1, 6, kinari[0])
    put(img, 2, 6, white[6])
    put(img, 3, 6, white[5])
    put(img, 4, 6, white[4])
    put(img, 5, 6, wood[5])
    put(img, 6, 6, wood[0])
    put(img, 1, 7, kinari[0])
    put(img, 2, 7, kinari[4])
    put(img, 3, 7, kinari[2])
    put(img, 4, 7, kinari[0])
    hspan(img, 1, 3, 8, kinari[0])

    # 6. Foreground Twig Kickstand propping up the deck (x=11..16, y=22..29)
    kickstand_pixels = [
        (15, 22, wood[0]), (16, 22, wood[4]), (17, 22, wood[0]),
        (14, 23, wood[0]), (15, 23, wood[5]), (16, 23, wood[2]), (17, 23, wood[0]),
        (14, 24, wood[0]), (15, 24, wood[5]), (16, 24, wood[0]),
        (13, 25, wood[0]), (14, 25, wood[5]), (15, 25, wood[2]), (16, 25, wood[0]),
        (13, 26, wood[0]), (14, 26, wood[5]), (15, 26, wood[0]),
        (12, 27, wood[0]), (13, 27, wood[5]), (14, 27, wood[3]), (15, 27, wood[0]),
        # Small forked twig foot resting on the ground at y=28..29
        (11, 28, wood[0]), (12, 28, wood[6]), (13, 28, wood[3]), (14, 28, wood[4]), (15, 28, wood[0]),
        (11, 29, wood[0]), (12, 29, wood[0]), (14, 29, wood[0]), (15, 29, wood[0]),
    ]
    for kx, ky, kc in kickstand_pixels:
        put(img, kx, ky, kc)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sycamore-seed-seesaw", (48, 16), draw_sycamore_seed_seesaw),
        ("fa-raspberry-tea-caddy", (32, 32), draw_raspberry_tea_caddy),
        ("fa-birch-button-scooter", (32, 32), draw_birch_button_scooter),
    ]

    for sprite_id, (w, h), builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()