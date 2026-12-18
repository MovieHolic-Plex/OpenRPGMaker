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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_red_wheel(img: Image.Image, cx: int, cy: int) -> None:
    red = PAL["red"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    # Subtle 1px back-right tire thickness for 3/4 volume
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 <= 28:
                bx, by = cx + dx + 1, cy + dy
                if dx >= 1:
                    px(img, bx, by, red[0])

    # Clean 11x11 circular spoked red wheel
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 > 28:
                continue
            x, y = cx + dx, cy + dy
            if d2 >= 20:
                px(img, x, y, red[0])
            elif d2 >= 11:
                light = dx + dy
                if (dx, dy) in ((-2, -3), (-3, -2)):
                    px(img, x, y, red[5])
                elif light <= -2:
                    px(img, x, y, red[4])
                elif light <= 2:
                    px(img, x, y, red[3])
                elif light <= 4:
                    px(img, x, y, red[2])
                else:
                    px(img, x, y, red[1])
            else:
                # Interior: brass hub, 4 cardinal spokes, dark cutout quadrants
                if abs(dx) <= 1 and abs(dy) <= 1:
                    if dx == 0 and dy == 0:
                        px(img, x, y, cream[5])
                    elif dx + dy < 0:
                        px(img, x, y, yellow[3])
                    elif abs(dx) + abs(dy) == 1:
                        px(img, x, y, red[2])
                    else:
                        px(img, x, y, red[1])
                elif dx == 0 or dy == 0:
                    if dx + dy < 0:
                        px(img, x, y, red[4])
                    else:
                        px(img, x, y, red[2])
                else:
                    px(img, x, y, kuro[0] if y <= 25 else asphalt[0])


def draw_chestnut(img: Image.Image, cx: int, cy: int, split: bool = False) -> None:
    cha = PAL["cha"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]

    # Plump 4x3 roasted chestnut mound
    px(img, cx, cy - 1, cha[4])
    px(img, cx + 1, cy - 1, cha[3])

    px(img, cx - 1, cy, cha[5])
    px(img, cx, cy, cream[5] if split else floorwood[3])
    px(img, cx + 1, cy, cha[6] if split else cha[3])
    px(img, cx + 2, cy, cha[1])

    px(img, cx - 1, cy + 1, cha[2])
    px(img, cx, cy + 1, cha[1])
    px(img, cx + 1, cy + 1, cha[0])


def draw_chestnut_roaster() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]

    # 1. Soft ground contact shadow
    hline(img, 7, 40, 28, pavement[0])
    hline(img, 5, 41, 29, pavement[0])
    hline(img, 7, 16, 29, asphalt[0])
    hline(img, 18, 28, 29, asphalt[0])
    hline(img, 30, 39, 29, asphalt[0])
    hline(img, 7, 16, 30, pavement[0])
    hline(img, 19, 27, 30, pavement[0])
    hline(img, 30, 39, 30, pavement[0])

    # 2. Left wrought-iron utility rail / side loop (x=3..7, y=10..15)
    hline(img, 4, 6, 10, kuro[0])
    hline(img, 3, 6, 11, kuro[4])
    px(img, 3, 11, kuro[0])
    px(img, 3, 12, kuro[3])
    px(img, 4, 12, kuro[0])
    px(img, 3, 13, kuro[2])
    px(img, 4, 13, kuro[0])
    hline(img, 4, 6, 14, kuro[2])
    px(img, 3, 14, kuro[0])
    hline(img, 4, 6, 15, kuro[0])

    # 3. Right push-handle iron brackets & turned wooden grip (x=38..45, y=8..16)
    hline(img, 38, 42, 9, kuro[0])
    hline(img, 38, 42, 10, kuro[3])
    hline(img, 38, 42, 11, kuro[0])

    hline(img, 38, 43, 14, kuro[2])
    hline(img, 38, 43, 15, kuro[0])

    # Turned wooden crossbar in 3/4 perspective
    wood_pts = [
        (42, 8, wood[0]), (43, 8, wood[0]),
        (42, 9, cedar[5]), (43, 9, cedar[4]), (44, 9, wood[0]),
        (42, 10, wood[0]), (43, 10, cedar[5]), (44, 10, cedar[3]), (45, 10, wood[0]),
        (43, 11, wood[0]), (44, 11, cedar[4]), (45, 11, cedar[2]), (46, 11, wood[0]),
        (43, 12, wood[0]), (44, 12, cedar[4]), (45, 12, cedar[2]), (46, 12, wood[0]),
        (43, 13, wood[0]), (44, 13, cedar[3]), (45, 13, cedar[1]), (46, 13, wood[0]),
        (44, 14, cedar[2]), (45, 14, cedar[1]), (46, 14, wood[0]),
        (44, 15, wood[0]), (45, 15, wood[0]),
    ]
    for wx, wy, wc in wood_pts:
        px(img, wx, wy, wc)

    # 4. Squat black roasting cart top plane (x=7..38, y=6..12)
    draw.polygon([(9, 6), (36, 6), (38, 8), (38, 12), (7, 12), (7, 8)], fill=kuro[3])
    for y in range(7, 13):
        for x in range(8, 38):
            if x + y < 25:
                px(img, x, y, kuro[4])
            elif x < 27:
                px(img, x, y, kuro[3])
            else:
                px(img, x, y, kuro[2])
    # Top deck outline
    hline(img, 9, 36, 6, kuro[0])
    px(img, 8, 7, kuro[0])
    px(img, 37, 7, kuro[0])
    for y in range(8, 13):
        px(img, 7, y, kuro[0])
        px(img, 38, y, kuro[0])
    # Top-left deck specular edge
    hline(img, 9, 15, 7, kuro[5])

    # Overhanging horizontal iron trim molding (y=13..14)
    hline(img, 6, 39, 13, kuro[3])
    hline(img, 7, 16, 13, kuro[4])
    hline(img, 29, 38, 13, kuro[2])
    px(img, 6, 13, kuro[0])
    px(img, 39, 13, kuro[0])

    hline(img, 6, 39, 14, kuro[1])
    hline(img, 7, 18, 14, kuro[2])
    px(img, 6, 14, kuro[0])
    px(img, 39, 14, kuro[0])

    # 5. Squat front cast-iron body (x=7..38, y=15..25)
    rect(img, 7, 15, 38, 25, kuro[1])
    rect(img, 8, 15, 14, 24, kuro[2])
    rect(img, 33, 15, 37, 24, kuro[0])
    rect(img, 31, 15, 34, 24, kuro[1])

    # Under-trim shadow line & corner posts with rivets
    hline(img, 8, 37, 15, kuro[0])
    for y in range(16, 25):
        px(img, 8, y, kuro[3])
        px(img, 36, y, kuro[1])
    px(img, 9, 17, kuro[4])
    px(img, 35, 17, kuro[3])

    # Outer front body outline
    for y in range(15, 26):
        px(img, 7, y, kuro[0])
        px(img, 38, y, kuro[0])
    hline(img, 7, 38, 25, kuro[0])

    # 6. Round 3/4 top roasting pan (cx=22.5, cy=8.0, rx=12.0, ry=5.2)
    cx_p, cy_p = 22.5, 8.0
    rx_p, ry_p = 12.0, 5.2

    # Front pan vertical wall (2px deep curved iron lip resting on top deck)
    for y in range(8, 16):
        for x in range(10, 36):
            nx = (x - cx_p) / rx_p
            ny_wall = (y - (cy_p + 1.8)) / ry_p
            if nx * nx + ny_wall * ny_wall <= 1.0:
                if nx * nx + ((y - (cy_p + 0.8)) / ry_p) ** 2 > 0.88:
                    if x < 17:
                        px(img, x, y, kuro[3])
                    elif x < 28:
                        px(img, x, y, kuro[2])
                    else:
                        px(img, x, y, kuro[1])
            # Bottom outer pan contour
            if 0.86 <= nx * nx + ny_wall * ny_wall <= 1.08 and y >= 10:
                px(img, x, y, kuro[0])

    # Pan interior bed & raised metallic rim
    for y in range(2, 14):
        for x in range(10, 36):
            nx = (x - cx_p) / rx_p
            ny = (y - cy_p) / ry_p
            d = nx * nx + ny * ny
            if d <= 1.04:
                if d >= 0.84:
                    px(img, x, y, kuro[0])
                elif d >= 0.64:
                    if x + y < 27:
                        px(img, x, y, steel[4])
                    elif x < 26:
                        px(img, x, y, kuro[4])
                    else:
                        px(img, x, y, kuro[2])
                else:
                    # Dark hot roasting sand/charcoal bed
                    px(img, x, y, asphalt[0] if (x + y) % 2 == 0 else kuro[1])

    # Small side loop handles on the round pan
    for hx, col in ((9, kuro[0]), (10, kuro[4]), (35, kuro[3]), (36, kuro[0])):
        px(img, hx, 8, col)
        px(img, hx, 9, kuro[0])

    # Heaped roasted chestnuts mounding above the pan rim (back-to-front)
    chestnut_positions = [
        (19, 2, False), (22, 2, True), (25, 2, False),
        (16, 4, False), (20, 4, False), (24, 4, True), (28, 4, False),
        (14, 6, True), (18, 6, False), (22, 5, True), (26, 6, False), (30, 6, False),
        (13, 8, False), (17, 8, True), (21, 7, False), (25, 8, True), (29, 8, False),
        (16, 10, False), (20, 9, True), (24, 10, False), (28, 9, False),
    ]
    for nx, ny, is_split in chestnut_positions:
        draw_chestnut(img, nx, ny, split=is_split)

    # Re-establish front lip catchlight of round pan cradling the chestnut heap
    for x in range(14, 32):
        nx = (x - cx_p) / rx_p
        ry_front = cy_p + ry_p * math.sqrt(max(0.0, 1.0 - nx * nx))
        fy = int(round(ry_front))
        px(img, x, fy, kuro[4] if x < 24 else kuro[3])
        px(img, x, fy + 1, kuro[2] if x < 24 else kuro[1])
        px(img, x, fy + 2, kuro[0])

    # 7. Amber vent low on the front (x=18..27, y=18..24)
    rect(img, 18, 18, 27, 24, kuro[0])
    hline(img, 19, 26, 18, kuro[3])
    # Warm amber bounce light on lower iron sill
    hline(img, 19, 26, 24, orange[1])
    hline(img, 20, 25, 24, orange[2])
    hline(img, 20, 25, 25, cha[1])

    # Glowing amber coal firebox interior (x=19..26, y=19..23)
    hline(img, 19, 26, 19, orange[2])
    hline(img, 19, 26, 20, orange[3])
    hline(img, 20, 25, 20, orange[4])
    hline(img, 19, 26, 21, orange[4])
    hline(img, 20, 25, 21, orange[5])
    hline(img, 19, 26, 22, orange[4])
    px(img, 20, 22, yellow[4])
    px(img, 22, 22, orange[5])
    px(img, 23, 22, yellow[4])
    px(img, 25, 22, orange[5])
    hline(img, 19, 26, 23, orange[2])
    hline(img, 20, 25, 23, orange[3])

    # Heated dark iron grate bars forming 3 bright amber vent slots
    for gy in range(19, 24):
        px(img, 21, gy, orange[0])
        px(img, 24, gy, orange[0])

    # 8. Two spoked red wheels flanking the low front amber vent
    draw_red_wheel(img, 11, 23)
    draw_red_wheel(img, 34, 23)

    return img


def draw_berry_ice_wreath() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    tile = PAL["tile"]
    glass = PAL["glass"]
    red = PAL["red"]
    foliage = PAL["foliage"]
    midori = PAL["midori"]

    # 1. Soft wintry ground contact shadow (y=27..30)
    hline(img, 4, 27, 28, coolwhite[0])
    hline(img, 3, 28, 29, tile[1])
    hline(img, 7, 24, 29, tile[0])
    hline(img, 6, 25, 30, tile[1])

    # 2. Sculpted 3/4 snowbank behind and beneath the leaning ice wreath
    snow_mask: set[tuple[int, int]] = set()
    top_profile: dict[int, int] = {}
    bot_profile: dict[int, int] = {}

    for x in range(1, 31):
        # Diagonal billowing snowdrift higher on upper-right/back
        if x <= 5:
            ty = 13 - (x - 1)
        elif x <= 13:
            ty = int(round(9.0 - 0.55 * (x - 5)))
        elif x <= 23:
            ty = int(round(3.0 + 0.15 * abs(x - 19)))
        elif x <= 27:
            ty = int(round(4.0 + 1.6 * (x - 23)))
        else:
            ty = int(round(11.0 + 2.2 * (x - 27)))

        if x <= 4:
            by = 23 + (x - 1)
        elif x <= 11:
            by = 27
        elif x <= 20:
            by = 28
        elif x <= 27:
            by = 27 - int((x - 20) * 0.3)
        else:
            by = 25 - (x - 27) * 2

        top_profile[x] = ty
        bot_profile[x] = by
        for y in range(ty, by + 1):
            if 1 <= y <= 29:
                snow_mask.add((x, y))

    for (x, y) in snow_mask:
        ty = top_profile[x]
        depth = y - ty
        # Top-left lit snowdrift crown vs shaded front slope
        if depth <= 2 and x <= 23:
            col = white[6]
        elif depth <= 4 and x <= 25:
            col = coolwhite[5]
        elif depth <= 8 and x <= 26:
            col = coolwhite[4]
        elif x + y <= 38:
            col = coolwhite[3]
        elif x + y <= 46:
            col = coolwhite[2]
        else:
            col = coolwhite[1]

        # Cast shadow of leaning wreath onto snowbank (visible through hole & right side)
        dx_s = (x - 16.5) / 10.5
        dy_s = (y - 16.0) / 9.0
        if 0.15 <= dx_s * dx_s + dy_s * dy_s <= 1.18 and x >= 12 and y >= 10:
            if col == coolwhite[4]:
                col = coolwhite[3]
            elif col == coolwhite[3]:
                col = coolwhite[2]
            elif col == coolwhite[2]:
                col = coolwhite[1]

        px(img, x, y, col)

    # Outline snowbank with darkest shade of coolwhite ramp
    for (x, y) in snow_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in snow_mask:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, coolwhite[0])

    # 3. Thick ring of clear blue ice leaning back against the snowbank
    cx_f, cy_f = 14.5, 16.2
    cx_b, cy_b = 15.4, 14.6
    rx_o, ry_o = 10.2, 8.9
    rx_i, ry_i = 4.2, 3.4

    ice_mask: set[tuple[int, int]] = set()
    front_ring: set[tuple[int, int]] = set()
    back_ring: set[tuple[int, int]] = set()
    front_hole: set[tuple[int, int]] = set()
    back_hole: set[tuple[int, int]] = set()

    for y in range(4, 27):
        for x in range(3, 28):
            df_o = ((x - cx_f) / rx_o) ** 2 + ((y - cy_f) / ry_o) ** 2
            df_i = ((x - cx_f) / rx_i) ** 2 + ((y - cy_f) / ry_i) ** 2
            db_o = ((x - cx_b) / rx_o) ** 2 + ((y - cy_b) / ry_o) ** 2
            db_i = ((x - cx_b) / rx_i) ** 2 + ((y - cy_b) / ry_i) ** 2

            if df_i < 1.0:
                front_hole.add((x, y))
            if db_i < 1.0:
                back_hole.add((x, y))
            if df_o <= 1.0 and df_i >= 1.0:
                front_ring.add((x, y))
            if db_o <= 1.0 and db_i >= 1.0:
                back_ring.add((x, y))

    # Open through-hole is where both front and back holes overlap
    through_hole = front_hole & back_hole
    ice_mask = (front_ring | back_ring | (front_hole - through_hole) | (back_hole - through_hole)) - through_hole

    # Identify 1px boundary of the ice ring
    ice_edge: set[tuple[int, int]] = set()
    for (x, y) in ice_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in ice_mask:
                ice_edge.add((x, y))
                break

    for (x, y) in ice_mask:
        # Top/upper-back bevel plane and lower-inner hole shelf catch bright sky light
        is_top_bevel = ((x, y) not in front_ring) or ((x, y) in front_hole and (x, y) not in back_hole)
        light = (x - 14.5) + (y - 15.5)
        sheen = ((x + y * 2) % 9 in (0, 1))

        if is_top_bevel:
            if light < -5:
                col = coolwhite[5]
            elif light < 4:
                col = glass[6]
            else:
                col = glass[5]
        else:
            if light < -7:
                col = glass[6]
            elif light < -1:
                col = glass[6] if sheen else glass[5]
            elif light < 6:
                col = glass[5] if sheen else glass[4]
            elif light < 11:
                col = glass[4] if sheen else glass[3]
            else:
                col = glass[2]

        px(img, x, y, col)

    # Crisp diagonal ice refraction highlights on upper-left & right arcs
    for hx, hy in ((7, 11), (8, 10), (9, 9), (10, 8), (6, 14), (7, 13), (21, 10), (22, 11)):
        if (hx, hy) in ice_mask and (hx, hy) not in ice_edge:
            px(img, hx, hy, coolwhite[5])

    # Outline ice ring using dark shades of glass ramp
    for (x, y) in ice_edge:
        near_hole = any((nx, ny) in through_hole for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if near_hole:
            if y <= 15:
                px(img, x, y, glass[0])
            else:
                px(img, x, y, glass[2])
        else:
            if x + y < 25:
                px(img, x, y, glass[2])
            elif x + y < 33:
                px(img, x, y, glass[1])
            else:
                px(img, x, y, glass[0])

    # 4. Frozen botanicals inside the lower curve (strictly inside ice interior)
    ice_interior = ice_mask - ice_edge

    def put_inside_ice(ix: int, iy: int, col: tuple[int, int, int, int]) -> None:
        if (ix, iy) in ice_interior:
            px(img, ix, iy, col)

    # One dark fir tip curving up-right along the lower-right ice curve (x=14..22, y=17..23)
    fir_pixels = [
        # Central dark stem spine
        (14, 22, foliage[0]), (15, 22, foliage[0]), (16, 22, foliage[0]),
        (17, 21, foliage[0]), (18, 21, foliage[0]), (19, 20, foliage[0]),
        (20, 19, foliage[0]), (21, 18, foliage[1]),
        # Upper-side dark evergreen needles
        (15, 21, foliage[1]), (16, 20, foliage[2]), (16, 21, foliage[1]),
        (17, 19, midori[2]), (17, 20, foliage[2]),
        (18, 19, foliage[2]), (19, 18, midori[2]), (19, 19, foliage[1]),
        (20, 17, midori[2]), (20, 18, foliage[2]), (21, 17, foliage[2]),
        # Lower-side dark evergreen needles
        (16, 23, foliage[0]), (17, 23, foliage[1]),
        (18, 22, foliage[1]), (19, 22, foliage[0]),
        (20, 21, foliage[1]), (21, 20, foliage[1]), (22, 19, foliage[0]),
    ]
    for fx, fy, fc in fir_pixels:
        put_inside_ice(fx, fy, fc)

    # Red berry clusters frozen in the lower-left and bottom-center curve
    def draw_frozen_berry(bx: int, by: int, bright: bool = False) -> None:
        put_inside_ice(bx, by, red[5] if bright else red[4])
        put_inside_ice(bx + 1, by, red[3])
        put_inside_ice(bx, by + 1, red[2])
        put_inside_ice(bx + 1, by + 1, red[1])

    # Cluster 1 (lower-left curve)
    draw_frozen_berry(7, 17, bright=False)
    draw_frozen_berry(9, 18, bright=True)
    draw_frozen_berry(8, 20, bright=False)

    # Cluster 2 (bottom-center curve beside the base of the fir tip)
    draw_frozen_berry(11, 20, bright=True)
    draw_frozen_berry(10, 22, bright=False)
    draw_frozen_berry(13, 22, bright=True)

    # Translucent clear-blue ice glaze glints skimming over frozen botanicals
    for gx, gy, gc in (
        (8, 17, glass[5]),
        (10, 19, glass[6]),
        (12, 21, glass[5]),
        (17, 20, glass[5]),
        (20, 18, glass[6]),
        (11, 24, glass[5]),
        (12, 24, glass[5]),
        (13, 24, glass[4]),
        (14, 24, glass[4]),
    ):
        put_inside_ice(gx, gy, gc)

    # 5. Small foreground snow lip cradling the very bottom of the leaning ice ring
    hline(img, 10, 16, 25, coolwhite[4])
    hline(img, 17, 19, 25, coolwhite[3])
    hline(img, 9, 15, 26, coolwhite[3])
    hline(img, 16, 20, 26, coolwhite[2])
    hline(img, 9, 20, 27, coolwhite[0])

    return img


def draw_hot_water_bottle() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    brick = PAL["brick"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    cmap = {
        "s": pavement[0],
        "S": ink[0],
        "c": cream[0],
        "1": cream[1],
        "2": cream[2],
        "3": cream[3],
        "4": cream[4],
        "5": cream[5],
        "6": cream[6],
        "b": brick[0],
        "A": brick[1],
        "B": brick[2],
        "C": brick[3],
        "D": brick[4],
        "E": brick[5],
        "F": brick[6],
    }

    # Strict 3/4 top-down plump brick-red hot-water bottle lying flat:
    # - Short cream stopper at top (y=0..2)
    # - Rounded shoulders flaring wide (y=4..5)
    # - Three deep horizontal ribs down its broad belly (y=6, 8, 10)
    # - Thick plump front bolster wall (y=11..13) & soft contact shadow (y=13..15)
    grid = [
        "......cccc......",
        ".....c6542c.....",
        "....bD4321Bb....",
        "....bCCBBABb....",
        "..bEFFDDDDCBBb..",
        ".bEEDDDDDDCCBBb.",
        ".bEDBBBBAAAACAb.",
        ".bEDEEEDDDDCCAb.",
        ".bDDBBBBAAAACAb.",
        ".bDDEEEDDDDCBAb.",
        ".bDCBBBBAAAABAb.",
        ".bDCEEECCCCBBAb.",
        ".bCCBCCCCBBAAAb.",
        "..bBBBBBAAAAAbS.",
        "..sbbbbbbbbbbSs.",
        "...ssSSSSSSSss..",
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                px(img, x, y, cmap[ch])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-chestnut-roaster", (48, 32), draw_chestnut_roaster()),
        ("fa-berry-ice-wreath", (32, 32), draw_berry_ice_wreath()),
        ("fa-winter-hot-water-bottle", (16, 16), draw_hot_water_bottle()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()