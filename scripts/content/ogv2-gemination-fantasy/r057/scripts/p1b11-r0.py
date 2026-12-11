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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        set_px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        set_px(img, x, y, col)


def draw_splayed_leg(
    img: Image.Image,
    x_top: float,
    y_top: int,
    x_bot: float,
    y_bot: int,
    c_out: tuple[int, int, int, int],
    c_core: tuple[int, int, int, int],
    c_shade: tuple[int, int, int, int],
) -> None:
    steps = max(1, y_bot - y_top)
    for i in range(steps + 1):
        y = y_top + i
        t = i / steps
        xc = int(round(x_top + (x_bot - x_top) * t))
        if i == steps:
            set_px(img, xc - 1, y, c_out)
            set_px(img, xc, y, c_out)
        elif i == steps - 1:
            set_px(img, xc - 1, y, c_out)
            set_px(img, xc, y, c_shade)
            set_px(img, xc + 1, y, c_out)
        else:
            set_px(img, xc - 1, y, c_out)
            set_px(img, xc, y, c_core)
            set_px(img, xc + 1, y, c_out)


def draw_spoon_back(img: Image.Image, ox: int, oy: int, tier: int) -> None:
    fw = PAL["floorwood"]
    gleam = PAL["cha"][7]
    c_out = fw[0]
    c_top = gleam if tier == 2 else fw[5]
    c_hi = fw[5] if tier >= 1 else fw[4]
    c_mid = fw[4] if tier >= 1 else fw[3]
    c_dish = fw[3] if tier >= 1 else fw[2]
    c_sh = fw[2] if tier >= 1 else fw[1]

    spans = {
        0: (5, 12),
        1: (3, 14),
        2: (2, 15),
        3: (1, 16),
        4: (0, 17),
        5: (0, 17),
        6: (0, 17),
        7: (0, 17),
        8: (1, 16),
        9: (2, 15),
        10: (3, 14),
    }

    for dy, (xl, xr) in spans.items():
        y = oy + dy
        for dx in range(xl, xr + 1):
            x = ox + dx
            if dy == 0 or dx == xl or dx == xr:
                col = c_out
            elif dy == 1:
                if dx in (xl + 1, xr - 1):
                    col = c_hi
                else:
                    col = c_top
            elif dy == 2:
                if dx <= 6:
                    col = c_top if tier == 2 and dx in (4, 5) else c_hi
                elif dx <= 12:
                    col = c_hi
                else:
                    col = c_mid
            elif dy in (3, 4, 5, 6, 7):
                if dx in (xl + 1, xl + 2):
                    col = c_hi if dy <= 6 else c_mid
                elif dx in (xr - 1, xr - 2):
                    col = c_sh if dx == xr - 1 else c_dish
                else:
                    # Concave spoon bowl shading: gentle dished depression inside
                    dist_from_tl = (dx - 5) + (dy - 4)
                    if 4 <= dx <= 9 and dy in (3, 4):
                        col = c_dish
                    elif 8 <= dx <= 13 and dy in (5, 6, 7):
                        col = c_hi if (tier == 2 and dx in (10, 11) and dy == 6) else c_mid
                    elif dist_from_tl < 3:
                        col = c_dish
                    else:
                        col = c_mid
            elif dy == 8:
                if dx == xl + 1:
                    col = c_hi
                elif dx == xr - 1:
                    col = c_sh
                elif 5 <= dx <= 12:
                    col = c_mid
                else:
                    col = c_dish
            elif dy == 9:
                if 5 <= dx <= 12:
                    col = c_sh
                elif dx < 5:
                    col = c_mid
                else:
                    col = c_dish
            else:  # dy == 10
                if dx == xl + 1:
                    col = c_mid
                elif dx == xr - 1:
                    col = c_sh
                else:
                    col = c_dish
            set_px(img, x, y, col)

    # Lower waist stiles & central spoon stem (dy = 11..15)
    for dy in range(11, 16):
        y = oy + dy
        # Left stile: dx = 3..5
        set_px(img, ox + 3, y, c_out)
        set_px(img, ox + 4, y, c_hi if dy <= 13 else c_mid)
        set_px(img, ox + 5, y, c_out)
        # Central spoon splat stem: dx = 7..10
        set_px(img, ox + 7, y, c_out)
        set_px(img, ox + 8, y, c_mid)
        set_px(img, ox + 9, y, c_dish)
        set_px(img, ox + 10, y, c_out)
        # Right stile: dx = 12..14
        set_px(img, ox + 12, y, c_out)
        set_px(img, ox + 13, y, c_dish if dy <= 13 else c_sh)
        set_px(img, ox + 14, y, c_out)


def draw_chair_seat(img: Image.Image, sx: int, sy: int, tier: int) -> None:
    fw = PAL["floorwood"]
    gleam = PAL["cha"][7]
    c_out = fw[0]

    seat_spans = {
        0: (3, 15),
        1: (2, 16),
        2: (1, 17),
        3: (0, 18),
        4: (0, 18),
        5: (0, 18),
        6: (0, 18),
        7: (1, 17),
        8: (1, 17),
        9: (2, 16),
    }

    for dy, (xl, xr) in seat_spans.items():
        y = sy + dy
        for dx in range(xl, xr + 1):
            x = sx + dx
            if dy in (0, 9) or dx == xl or dx == xr:
                col = c_out
            elif dy == 1:
                col = fw[2] if dx > 12 else fw[3]
            elif dy in (2, 3, 4, 5, 6):
                if dx in (xl + 1, xl + 2):
                    col = fw[5] if dy >= 3 else fw[4]
                elif dx in (xr - 1, xr - 2):
                    col = fw[3] if dx == xr - 2 else fw[2]
                else:
                    # Carved saddle scoop on top seat plane + wood grain
                    if 4 <= dx <= 14 and 3 <= dy <= 5:
                        if dy == 4 and dx in (6, 7, 11, 12):
                            col = fw[3]
                        elif dx <= 9:
                            col = fw[4]
                        else:
                            col = fw[3]
                    else:
                        col = fw[5] if dx <= 10 else fw[4]
            elif dy == 7:
                # Rounded bullnose front lip
                if 3 <= dx <= 8 and tier == 2:
                    col = gleam
                elif dx <= 12:
                    col = fw[5]
                elif dx <= 15:
                    col = fw[4]
                else:
                    col = fw[3]
            else:  # dy == 8 front apron
                if dx <= 8:
                    col = fw[3]
                elif dx <= 13:
                    col = fw[2]
                else:
                    col = fw[1]
            set_px(img, x, y, col)


def make_spoonback_chair_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    _ = draw  # explicit pixel/scanline rendering below

    fw = PAL["floorwood"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Ground contact shadows (opaque dark ramp shades only)
    hline(img, 6, 28, 45, sh_soft)
    hline(img, 7, 11, 46, sh_dark)
    hline(img, 24, 28, 46, sh_dark)
    hline(img, 7, 10, 45, sh_dark)
    hline(img, 24, 27, 45, sh_dark)
    hline(img, 12, 16, 43, sh_soft)
    hline(img, 13, 15, 43, sh_dark)
    hline(img, 26, 30, 43, sh_soft)
    hline(img, 27, 29, 43, sh_dark)
    hline(img, 9, 25, 44, sh_soft)

    # 2. Rear-left & rear-right splayed leg sheaves + cross-stretchers
    # Cross-stretchers binding the leg bundle
    hline(img, 7, 23, 35, fw[0])
    hline(img, 8, 22, 36, fw[1])
    hline(img, 9, 24, 38, fw[0])
    hline(img, 10, 23, 39, fw[1])
    hline(img, 10, 25, 41, fw[0])

    # Rear-left inner legs (shaded)
    draw_splayed_leg(img, 11.5, 31, 10.5, 38, fw[0], fw[2], fw[1])
    draw_splayed_leg(img, 13.5, 31, 12.5, 40, fw[0], fw[2], fw[1])
    draw_splayed_leg(img, 15.5, 31, 14.2, 42, fw[0], fw[2], fw[1])

    # Rear-right outer splayed legs
    draw_splayed_leg(img, 22.5, 22, 25.0, 36, fw[0], fw[3], fw[2])
    draw_splayed_leg(img, 24.5, 26, 27.0, 39, fw[0], fw[3], fw[2])
    draw_splayed_leg(img, 26.2, 30, 28.5, 42, fw[0], fw[2], fw[1])

    # 3. Bottom Chair (Chair 1: seat sx=8, sy=23; back ox=10, oy=9)
    draw_splayed_leg(img, 9.5, 32, 8.0, 45, fw[0], fw[4], fw[2])
    draw_splayed_leg(img, 23.5, 32, 26.0, 45, fw[0], fw[3], fw[2])
    draw_chair_seat(img, 8, 23, tier=0)
    draw_spoon_back(img, 10, 9, tier=0)

    # 4. Middle Chair (Chair 2: seat sx=6, sy=19; back ox=7, oy=5)
    # Under-seat cast shadow onto Chair 1's seat
    hline(img, 9, 22, 29, fw[1])
    draw_splayed_leg(img, 7.2, 28, 5.2, 42, fw[0], fw[4], fw[3])
    draw_splayed_leg(img, 21.5, 28, 23.8, 42, fw[0], fw[4], fw[2])
    draw_chair_seat(img, 6, 19, tier=1)
    # Cast shadow from Chair 2 back onto Chair 1 back right step
    vline(img, 24, 10, 18, fw[1])
    draw_spoon_back(img, 7, 5, tier=1)

    # 5. Top Chair (Chair 3: seat sx=4, sy=15; back ox=4, oy=1)
    # Under-seat cast shadow onto Chair 2's seat
    hline(img, 7, 20, 25, fw[1])
    draw_splayed_leg(img, 5.0, 24, 2.8, 39, fw[0], fw[5], fw[3])
    draw_splayed_leg(img, 19.5, 24, 21.5, 39, fw[0], fw[4], fw[3])
    draw_chair_seat(img, 4, 15, tier=2)
    # Cast shadow from Chair 3 back onto Chair 2 back right step
    vline(img, 21, 6, 14, fw[1])
    draw_spoon_back(img, 4, 1, tier=2)

    # Clean dark mortise shadow where top chair's back meets top seat
    hline(img, 7, 18, 16, fw[1])
    set_px(img, 7, 16, fw[0])
    set_px(img, 18, 16, fw[0])

    return img


def make_mushroom_pie() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ced = PAL["cedar"]
    crm = PAL["cream"]
    cha = PAL["cha"]
    soi = PAL["soil"]
    kin = PAL["kinari"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Contact shadow beneath square cedar board
    hline(img, 4, 28, 15, sh_dark)
    set_px(img, 3, 15, sh_soft)
    set_px(img, 29, 14, sh_dark)
    set_px(img, 29, 13, sh_soft)
    set_px(img, 28, 12, sh_soft)

    # 2. Square cedar board in 3/4 top-down perspective (y=5..14, x=3..28)
    board_rows = {
        5: (7, 24),
        6: (6, 25),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (4, 27),
        11: (4, 27),
        12: (3, 28),
    }
    for y, (xl, xr) in board_rows.items():
        for x in range(xl, xr + 1):
            if y == 5 or x == xl or x == xr:
                col = ced[0]
            elif y == 12:
                # Front top bevel highlight of cedar board
                col = ced[6] if x <= 14 else (ced[5] if x <= 22 else ced[4])
            elif x == xl + 1:
                col = ced[6] if y <= 9 else ced[5]
            elif x == xr - 1:
                col = ced[3]
            else:
                # Wood grain texture across cedar top plane
                if (y == 7 and x in (8, 9, 10, 22, 23)) or (y == 9 and x in (6, 7, 8, 23, 24)):
                    col = ced[3]
                elif (y == 11 and x in (7, 8, 9, 10)):
                    col = ced[5]
                elif x + y <= 18:
                    col = ced[5]
                else:
                    col = ced[4]
            set_px(img, x, y, col)

    # Front thickness face of square cedar board (y=13..14)
    for x in range(3, 29):
        if x in (3, 28):
            set_px(img, x, 13, ced[0])
            set_px(img, x, 14, ced[0])
        else:
            front_col = ced[3] if x <= 11 else (ced[2] if x <= 20 else ced[1])
            set_px(img, x, 13, front_col)
            set_px(img, x, 14, ced[0])

    # Cast shadow of the pie onto the cedar board (right & wedge floor)
    hline(img, 20, 24, 10, ced[2])
    hline(img, 19, 25, 11, ced[2])
    set_px(img, 21, 9, ced[2])
    set_px(img, 22, 10, ced[1])
    set_px(img, 21, 11, ced[1])

    # 3. Pale pastry stem (x=10..21, y=8..12) with front-right wedge cutout (x=16..19)
    # Intact left half of stem (x=10..15, y=8..12)
    for y in range(8, 13):
        for x in range(10, 16):
            if x == 10 and y <= 11:
                set_px(img, x, y, crm[0])
            elif y == 12 and x >= 11:
                set_px(img, x, y, crm[0])
            elif x == 10 and y == 12:
                continue
            elif y == 8:
                set_px(img, x, y, crm[1])
            elif y == 9:
                set_px(img, x, y, crm[2] if x >= 13 else crm[3])
            else:
                if x in (11, 12):
                    set_px(img, x, y, crm[6] if y == 10 else crm[5])
                elif x in (13, 14):
                    set_px(img, x, y, crm[4])
                else:
                    set_px(img, x, y, crm[3])

    # Intact far-right stem wall behind the wedge (x=20..21, y=7..11)
    for y in range(7, 11):
        set_px(img, 20, y, crm[2] if y >= 9 else crm[1])
        set_px(img, 21, y, crm[0])
    set_px(img, 20, 11, crm[0])

    # 4. Domed brown crust cap overhanging stem (x=7..24, y=0..8)
    cap_rows = {
        0: (12, 19),
        1: (10, 21),
        2: (8, 23),
        3: (7, 24),
        4: (7, 24),
        5: (7, 24),
        6: (7, 24),
        7: (7, 23),
    }
    for y, (xl, xr) in cap_rows.items():
        for x in range(xl, xr + 1):
            # Carve out front-right missing wedge on lower cap rows
            if y == 5 and 16 <= x <= 18:
                continue
            if y == 6 and 16 <= x <= 20:
                continue
            if y == 7 and 16 <= x <= 20:
                continue

            if y == 0 or x == xl or x == xr:
                col = cha[1]
            elif y == 1 and x in (xl + 1, xr - 1):
                col = cha[1]
            elif y == 7 and x >= 21:
                col = cha[1]
            else:
                # Top-left golden baked dome lighting
                if 10 <= x <= 13 and y in (2, 3) and (x + y <= 14):
                    col = cha[7]
                elif x <= 14 and y <= 4:
                    col = cha[6]
                elif x <= 17 and y <= 5:
                    col = cha[5]
                elif x <= 13 and y <= 7:
                    col = cha[5] if y == 6 else cha[4]
                elif x <= 20:
                    col = cha[4]
                else:
                    col = cha[3] if y <= 4 else cha[2]
            set_px(img, x, y, col)

    # Front-left overhanging cap rim at y=8 (hangs past stem x=10 out to x=8..15)
    hline(img, 8, 15, 8, cha[1])
    set_px(img, 7, 7, cha[1])
    hline(img, 9, 14, 7, cha[3])
    set_px(img, 8, 7, cha[2])

    # Top crust steam vent slits
    set_px(img, 13, 2, cha[2])
    set_px(img, 14, 2, cha[3])
    set_px(img, 16, 3, cha[2])
    set_px(img, 17, 3, cha[2])

    # 5. Missing wedge cut walls & savoury mushroom filling (x=15..20, y=4..11)
    # Upper cut crust edges meeting at center apex (15, 4)
    set_px(img, 15, 4, cha[1])
    set_px(img, 16, 4, cha[1])
    set_px(img, 17, 4, cha[1])
    set_px(img, 18, 5, cha[1])
    set_px(img, 19, 5, cha[1])
    set_px(img, 20, 6, cha[1])
    set_px(img, 21, 6, cha[1])

    # Pale inner pastry lining along the cut edges
    vline(img, 15, 5, 11, crm[4])
    set_px(img, 15, 5, crm[5])
    set_px(img, 16, 5, crm[5])
    set_px(img, 17, 5, crm[4])
    set_px(img, 18, 6, crm[4])
    set_px(img, 19, 6, crm[3])
    set_px(img, 20, 7, crm[3])

    # Rich mushroom & gravy filling exposed inside the wedge
    filling_coords = [
        (16, 6, soi[2]), (17, 6, kin[4]),
        (16, 7, soi[1]), (17, 7, kin[3]), (18, 7, soi[2]), (19, 7, soi[1]),
        (16, 8, kin[4]), (17, 8, soi[2]), (18, 8, soi[3]), (19, 8, kin[3]), (20, 8, soi[1]),
        (16, 9, kin[3]), (17, 9, soi[1]), (18, 9, kin[4]), (19, 9, soi[2]), (20, 9, soi[1]),
        (16, 10, soi[2]), (17, 10, crm[3]), (18, 10, soi[2]), (19, 10, crm[2]),
    ]
    for fx, fy, fcol in filling_coords:
        set_px(img, fx, fy, fcol)

    # Cut bottom pastry base edge & crumbs on the cedar board
    set_px(img, 16, 11, crm[3])
    set_px(img, 17, 11, crm[0])
    set_px(img, 18, 11, crm[0])
    set_px(img, 19, 10, crm[0])
    set_px(img, 16, 12, crm[0])

    # Tiny pastry crumbs sitting on the exposed cedar board wedge space
    set_px(img, 19, 11, crm[5])
    set_px(img, 21, 12, cha[6])

    return img


def make_clothespin_linen() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    blu = PAL["blue"]
    crm = PAL["cream"]
    fw = PAL["floorwood"]
    stl = PAL["steel"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Ground contact shadow
    hline(img, 3, 28, 14, sh_dark)
    hline(img, 4, 26, 15, sh_soft)
    hline(img, 12, 21, 15, sh_dark)
    set_px(img, 2, 14, sh_soft)
    set_px(img, 29, 14, sh_soft)

    # 2. Broad stack of folded blue and cream tablecloths (x=2..25, y=1..13)
    # Top plane: folded blue tablecloth (y=1..6)
    top_rows = {
        1: (5, 23),
        2: (4, 24),
        3: (3, 25),
        4: (2, 25),
        5: (2, 25),
        6: (2, 24),
    }
    for y, (xl, xr) in top_rows.items():
        for x in range(xl, xr + 1):
            if y == 1 or x == xl or (x == xr and y <= 3):
                col = blu[0]
            elif y == 2:
                col = blu[5] if x <= 14 else blu[4]
            elif y == 3:
                if x in (4, 5):
                    col = blu[5]
                elif x >= 21:
                    col = blu[3]
                else:
                    col = blu[4]
            elif y == 4:
                # Subtle soft center fold crease across top cloth
                if 8 <= x <= 19:
                    col = blu[3]
                elif x <= 7:
                    col = blu[5]
                else:
                    col = blu[3] if x >= 20 else blu[4]
            elif y == 5:
                # Pinched cloth depression near clamp on right (x>=20)
                if x >= 20:
                    col = blu[2] if x >= 21 else blu[3]
                elif x <= 12:
                    col = blu[5]
                else:
                    col = blu[4]
            else:  # y == 6 front roll of top blue cloth
                if x >= 20:
                    col = blu[1]
                elif x <= 15:
                    col = blu[3]
                else:
                    col = blu[2]
            set_px(img, x, y, col)

    # Separator outline below Layer 1 blue cloth
    hline(img, 3, 23, 7, blu[0])

    # Layer 2: Folded cream tablecloth (y=8..9)
    for x in range(2, 25):
        if x in (2, 24):
            set_px(img, x, 8, crm[0])
            set_px(img, x, 9, crm[0])
        elif x >= 20:
            set_px(img, x, 8, crm[2])
            set_px(img, x, 9, crm[1])
        else:
            set_px(img, x, 8, crm[5] if x <= 14 else crm[4])
            set_px(img, x, 9, crm[3] if x <= 14 else crm[2])
    set_px(img, 2, 7, crm[0])

    # Layer 3: Folded blue tablecloth (y=10..11)
    hline(img, 3, 23, 9, crm[0])
    for x in range(2, 25):
        if x in (2, 24):
            set_px(img, x, 10, blu[0])
            set_px(img, x, 11, blu[0])
        elif x >= 20:
            set_px(img, x, 10, blu[1])
            set_px(img, x, 11, blu[1])
        else:
            set_px(img, x, 10, blu[4] if x <= 12 else blu[3])
            set_px(img, x, 11, blu[2])

    # Layer 4: Bottom folded cream tablecloth (y=12..13, outline y=14)
    for x in range(2, 25):
        if x in (2, 24):
            set_px(img, x, 12, crm[0])
            set_px(img, x, 13, crm[0])
        else:
            set_px(img, x, 12, crm[5] if x <= 11 else crm[4])
            set_px(img, x, 13, crm[3] if x <= 15 else crm[2])
    hline(img, 3, 23, 14, crm[0])

    # Pinch crease lines radiating from clamp on the right
    set_px(img, 19, 5, blu[2])
    set_px(img, 20, 6, blu[1])
    set_px(img, 20, 8, crm[2])
    set_px(img, 20, 11, blu[1])

    # 3. Pointed corners alternating at the front (Blue -> Cream -> Blue)
    # Corner 1 (Left, Blue, draping from Layer 1 over Cream Layer 2, x=4..10, y=6..11)
    c1_rows = {
        6: (4, 10),
        7: (4, 10),
        8: (5, 9),
        9: (6, 8),
        10: (6, 8),
    }
    for y, (xl, xr) in c1_rows.items():
        for x in range(xl, xr + 1):
            if y >= 7 and (x == xl or x == xr):
                col = blu[0]
            elif x <= xl + 1:
                col = blu[5] if y <= 8 else blu[4]
            elif x == xr - 1:
                col = blu[2]
            else:
                col = blu[4] if y <= 8 else blu[3]
            set_px(img, x, y, col)
    set_px(img, 7, 11, blu[0])
    # Drop shadow from Corner 1
    set_px(img, 10, 8, crm[1])
    set_px(img, 9, 9, crm[1])
    set_px(img, 9, 10, blu[1])

    # Corner 2 (Center, Cream, draping from Layer 2 over Blue Layer 3, x=10..16, y=8..13)
    c2_rows = {
        8: (10, 16),
        9: (10, 16),
        10: (11, 15),
        11: (12, 14),
        12: (12, 14),
    }
    for y, (xl, xr) in c2_rows.items():
        for x in range(xl, xr + 1):
            if y >= 9 and (x == xl or x == xr):
                col = crm[0]
            elif x == xl and y == 8:
                col = crm[0]
            elif x == xr and y == 8:
                col = crm[0]
            elif x <= xl + 1:
                col = crm[6] if y <= 10 else crm[5]
            elif x == xr - 1:
                col = crm[3]
            else:
                col = crm[5] if y <= 10 else crm[4]
            set_px(img, x, y, col)
    set_px(img, 13, 13, crm[0])
    # Drop shadow from Corner 2
    set_px(img, 16, 10, blu[1])
    set_px(img, 15, 11, blu[1])
    set_px(img, 15, 12, crm[2])

    # Corner 3 (Right-front, Blue, draping from Layer 3 over Cream Layer 4, x=16..22, y=10..14)
    c3_rows = {
        10: (16, 22),
        11: (16, 22),
        12: (17, 21),
        13: (18, 20),
    }
    for y, (xl, xr) in c3_rows.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = blu[0]
            elif x <= xl + 1:
                col = blu[4]
            elif x == xr - 1:
                col = blu[2]
            else:
                col = blu[3]
            set_px(img, x, y, col)
    set_px(img, 19, 14, blu[0])
    set_px(img, 22, 12, crm[2])
    set_px(img, 21, 13, crm[1])

    # 4. Thick wooden clamp gripping the right side (x=21..30, y=1..13)
    # Upper wooden jaw biting top of stack (x=21..26, y=3..6)
    hline(img, 22, 25, 3, fw[0])
    set_px(img, 21, 4, fw[0])
    hline(img, 22, 25, 4, fw[5])
    set_px(img, 21, 5, fw[0])
    hline(img, 22, 25, 5, fw[3])
    hline(img, 21, 25, 6, fw[0])

    # Upper wooden squeeze handle angling right (x=26..30, y=1..5)
    hline(img, 27, 29, 1, fw[0])
    set_px(img, 26, 2, fw[0])
    hline(img, 27, 29, 2, fw[5])
    set_px(img, 30, 2, fw[0])
    hline(img, 26, 29, 3, fw[4])
    set_px(img, 30, 3, fw[0])
    hline(img, 26, 29, 4, fw[2])
    set_px(img, 26, 4, fw[3])
    set_px(img, 30, 4, fw[0])
    hline(img, 27, 30, 5, fw[0])

    # Lower wooden jaw gripping bottom of stack (x=22..26, y=10..13)
    hline(img, 22, 25, 10, fw[0])
    set_px(img, 22, 11, fw[0])
    hline(img, 23, 25, 11, fw[3])
    set_px(img, 22, 12, fw[0])
    hline(img, 23, 25, 12, fw[1])
    hline(img, 22, 25, 13, fw[0])

    # Lower wooden squeeze handle angling down-right (x=26..30, y=9..13)
    hline(img, 27, 29, 9, fw[0])
    hline(img, 26, 29, 10, fw[4])
    set_px(img, 30, 10, fw[0])
    hline(img, 26, 29, 11, fw[3])
    set_px(img, 30, 11, fw[0])
    hline(img, 26, 29, 12, fw[1])
    set_px(img, 26, 12, fw[2])
    set_px(img, 30, 12, fw[0])
    hline(img, 26, 29, 13, fw[0])

    # Thick steel spring coil & hinge at fulcrum (x=24..27, y=5..9)
    set_px(img, 25, 5, stl[0])
    set_px(img, 26, 5, stl[0])
    set_px(img, 24, 6, stl[0])
    set_px(img, 25, 6, stl[4])
    set_px(img, 26, 6, stl[6])
    set_px(img, 27, 6, stl[0])
    set_px(img, 24, 7, stl[0])
    set_px(img, 25, 7, stl[6])
    set_px(img, 26, 7, stl[4])
    set_px(img, 27, 7, stl[0])
    set_px(img, 24, 8, stl[0])
    set_px(img, 25, 8, stl[4])
    set_px(img, 26, 8, stl[2])
    set_px(img, 27, 8, stl[0])
    set_px(img, 25, 9, stl[0])
    set_px(img, 26, 9, stl[0])

    return img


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
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-spoonback-chair-stack", (32, 48), make_spoonback_chair_stack()),
        ("fa-market-mushroom-pie", (32, 16), make_mushroom_pie()),
        ("fa-market-clothespin-linen", (32, 16), make_clothespin_linen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()