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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE_RGBA[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def draw_round_biscuit(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
) -> None:
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Check if boundary pixel of the biscuit
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - cx) / rx
                    ndy = (ny - cy) / ry
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    if dx + dy < -0.2:
                        px(img, x, y, C("yellow", 2))
                    else:
                        px(img, x, y, C("straw", 0))
                else:
                    if dx + dy < -0.35:
                        px(img, x, y, C("cream", 6))
                    elif dx + dy < 0.25:
                        px(img, x, y, C("cream", 5))
                    else:
                        px(img, x, y, C("cream", 3))
    # Docker pinhole dots on biscuit top
    px(img, int(round(cx - 0.8)), int(round(cy)), C("straw", 1))
    px(img, int(round(cx + 0.8)), int(round(cy)), C("straw", 1))


def draw_biscuit_barrel_pack() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 14.5, 28.0, 9.2, 2.2, C("asphalt", 1))
    fill_ellipse(img, 25.5, 28.2, 4.4, 1.7, C("asphalt", 1))
    fill_ellipse(img, 14.5, 27.6, 7.6, 1.5, C("ink", 0))
    fill_ellipse(img, 25.2, 28.0, 3.2, 1.1, C("ink", 0))

    # 2. Upright wooden barrel body (x ~ 5..24, y ~ 7..28)
    row_spans: dict[int, tuple[int, int]] = {
        7: (6, 23),
        8: (6, 23),
        9: (6, 23),
        10: (6, 23),
        11: (5, 24),
        12: (5, 24),
        13: (5, 24),
        14: (5, 24),
        15: (5, 24),
        16: (5, 24),
        17: (5, 24),
        18: (5, 24),
        19: (5, 24),
        20: (5, 24),
        21: (6, 23),
        22: (6, 23),
        23: (6, 23),
        24: (6, 23),
        25: (7, 22),
        26: (8, 21),
        27: (10, 19),
        28: (12, 17),
    }

    # Precompute bottom-most y per column for clean bottom outline
    col_bottom: dict[int, int] = {}
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            col_bottom[x] = max(col_bottom.get(x, y), y)

    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == col_bottom[x]:
                px(img, x, y, C("wood", 0))
                continue

            # Vertical wooden staves with top-left illumination
            if x == 6:
                col = C("wood", 4)
            elif x in (7, 8):
                col = C("cedar", 5) if y < 23 else C("cedar", 4)
            elif x == 9:
                col = C("wood", 2)  # stave groove
            elif x in (10, 11):
                col = C("cedar", 5) if (x == 10 and 12 <= y <= 18) else C("cedar", 4)
            elif x == 12:
                col = C("wood", 6)
            elif x == 13:
                col = C("wood", 2)  # stave groove
            elif x in (14, 15):
                col = C("wood", 5)
            elif x == 16:
                col = C("wood", 4)
            elif x == 17:
                col = C("wood", 1)  # stave groove
            elif x in (18, 19):
                col = C("wood", 3)
            elif x == 20:
                col = C("wood", 1)  # stave groove
            elif x in (21, 22):
                col = C("wood", 2)
            else:
                col = C("wood", 1)

            # Slight darkening right above bottom outline for cylindrical volume
            if y == col_bottom[x] - 1:
                if x < 13:
                    col = C("wood", 3)
                elif x < 18:
                    col = C("wood", 2)
                else:
                    col = C("wood", 1)

            px(img, x, y, col)

    # Subtle wood grain details on staves
    px(img, 8, 16, C("cedar", 4))
    px(img, 8, 17, C("cedar", 4))
    px(img, 11, 15, C("wood", 5))
    px(img, 11, 24, C("wood", 5))
    px(img, 15, 17, C("wood", 4))
    px(img, 15, 18, C("wood", 4))

    # 3. Two curved iron hoops wrapping around the barrel in 3/4 view
    for base_y in (10, 19):
        for x in range(5, 25):
            norm = (x - 14.5) / 10.0
            dy = int(round(2.0 * math.sqrt(max(0.0, 1.0 - norm * norm))))
            yh = base_y + dy
            if x == 5 or x == 24:
                px(img, x, yh, C("steel", 0))
                px(img, x, yh + 1, C("steel", 0))
            else:
                if x == 6:
                    c_top, c_mid = C("steel", 3), C("steel", 2)
                elif x in (7, 8):
                    c_top, c_mid = C("steel", 6), C("steel", 5)
                elif x in (9, 10, 11, 12):
                    c_top, c_mid = C("steel", 4), C("steel", 3)
                elif x in (13, 14, 15, 16):
                    c_top, c_mid = C("steel", 3), C("steel", 2)
                elif x in (17, 18, 19, 20):
                    c_top, c_mid = C("steel", 2), C("steel", 1)
                else:
                    c_top, c_mid = C("steel", 1), C("steel", 0)

                px(img, x, yh, c_top)
                px(img, x, yh + 1, c_mid)
                px(img, x, yh + 2, C("steel", 0))

                # Hoop rivets
                if x == 11:
                    px(img, x, yh, C("steel", 6))
                elif x == 19:
                    px(img, x, yh, C("steel", 4))

    # 4. Open 3/4 barrel top plane (y = 4..11) + stacked round biscuits
    rim_cx, rim_cy = 14.5, 7.5
    rim_rx, rim_ry = 8.4, 3.6
    in_rx, in_ry = 6.7, 2.4

    # Draw outer wooden rim & dark open barrel interior
    for y in range(3, 12):
        for x in range(5, 24):
            dx = (x - rim_cx) / rim_rx
            dy = (y - rim_cy) / rim_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                idx = (x - rim_cx) / in_rx
                idy = (y - rim_cy) / in_ry
                if idx * idx + idy * idy <= 1.0:
                    if x > 15 and y <= 6:
                        px(img, x, y, C("darkwood", 2))
                    else:
                        px(img, x, y, C("darkwood", 0))
                else:
                    # Check if outer rim outline
                    is_outer = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if ((nx - rim_cx) / rim_rx) ** 2 + ((ny - rim_cy) / rim_ry) ** 2 > 1.0:
                            is_outer = True
                            break
                    if is_outer and y <= 8:
                        px(img, x, y, C("wood", 0))
                    elif is_outer and y >= 9:
                        px(img, x, y, C("wood", 1))
                    else:
                        if x < 12:
                            px(img, x, y, C("cedar", 5))
                        elif x < 17:
                            px(img, x, y, C("cedar", 4))
                        else:
                            px(img, x, y, C("wood", 4))

    # Stacked round biscuits inside open barrel top (back-left one peeking above rim)
    draw_round_biscuit(img, 17.2, 6.6, 3.0, 1.9)
    draw_round_biscuit(img, 11.2, 5.2, 3.2, 2.1)
    draw_round_biscuit(img, 16.5, 7.9, 3.1, 1.9)
    draw_round_biscuit(img, 13.0, 7.9, 3.2, 2.0)

    # Re-draw front wooden lip of barrel mouth over lower edges of front biscuits
    for y in range(8, 12):
        for x in range(6, 23):
            if y == 8 and 8 <= x <= 20:
                continue
            dx = (x - rim_cx) / rim_rx
            dy = (y - rim_cy) / rim_ry
            idx = (x - rim_cx) / in_rx
            idy = (y - rim_cy) / in_ry
            if dx * dx + dy * dy <= 1.0 and idx * idx + idy * idy > 1.0:
                is_outer = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                    if ((nx - rim_cx) / rim_rx) ** 2 + ((ny - rim_cy) / rim_ry) ** 2 > 1.0:
                        is_outer = True
                        break
                if is_outer:
                    px(img, x, y, C("wood", 1) if 8 <= x <= 21 else C("wood", 0))
                else:
                    if x < 12:
                        px(img, x, y, C("cedar", 5))
                    elif x < 17:
                        px(img, x, y, C("cedar", 4))
                    else:
                        px(img, x, y, C("wood", 4))

    # 5. Two stout leather backpack shoulder straps (oxblood brick ramp + brass hardware)
    # Left strap: bows out left past barrel edge, leaving transparent loop gap at x=4, y=15..18
    # Upper leather mount tab
    draw.rectangle([6, 11, 8, 12], fill=C("brick", 3))
    px(img, 6, 11, C("brick", 0))
    px(img, 8, 11, C("brick", 0))
    px(img, 7, 11, C("yellow", 5))  # brass rivet

    left_strap_rows = [
        (12, [(4, 0), (5, 5), (6, 4), (7, 2)]),
        (13, [(2, 0), (3, 5), (4, 4), (5, 0)]),
        (14, [(1, 0), (2, 5), (3, 3), (4, 0)]),
        (15, [(1, 0), (2, 5), (3, 1)]),
        (16, [(1, 0), (2, 4), (3, 0)]),
        (17, [(1, 0), (2, 4), (3, 0)]),
        (18, [(1, 0), (2, 4), (3, 1)]),
        (19, [(1, 0), (2, 4), (3, 2), (4, 0)]),
        (20, [(2, 0), (3, 3), (4, 2), (5, 0)]),
        (21, [(4, 0), (5, 3), (6, 2), (7, 0)]),
    ]
    for y, segs in left_strap_rows:
        for x, shade in segs:
            px(img, x, y, C("brick", shade))

    # Lower leather mount tab for left strap
    px(img, 7, 20, C("brick", 3))
    px(img, 8, 20, C("brick", 1))
    px(img, 7, 21, C("yellow", 4))  # brass rivet
    px(img, 8, 21, C("brick", 0))

    # Front-right strap: parallel backpack strap bowing forward-left with drop shadow on staves
    # Cast shadow on barrel behind bowed strap
    for y in range(14, 21):
        px(img, 18, y, C("wood", 0))
    for y in range(15, 20):
        px(img, 19, y, C("wood", 1))

    # Top mount tab on upper hoop
    for x in range(15, 19):
        px(img, x, 12, C("brick", 0) if x in (15, 18) else C("brick", 3))
        px(img, x, 13, C("brick", 0) if x in (15, 18) else C("brick", 4))
    px(img, 16, 13, C("yellow", 5))  # brass rivet

    front_strap_x = {
        14: 15,
        15: 14,
        16: 14,
        17: 14,
        18: 14,
        19: 14,
        20: 15,
        21: 15,
    }
    for y, xs in front_strap_x.items():
        px(img, xs, y, C("brick", 0))
        px(img, xs + 1, y, C("brick", 5))
        px(img, xs + 2, y, C("brick", 3))
        px(img, xs + 3, y, C("brick", 0))

    # Bright brass buckle on front strap (y = 17..18, x = 14..17)
    px(img, 14, 17, C("yellow", 5))
    px(img, 15, 17, C("yellow", 5))
    px(img, 16, 17, C("brick", 1))  # buckle tongue center
    px(img, 17, 17, C("yellow", 3))
    px(img, 14, 18, C("yellow", 4))
    px(img, 15, 18, C("yellow", 4))
    px(img, 16, 18, C("yellow", 3))
    px(img, 17, 18, C("yellow", 2))

    # Bottom mount tab on lower hoop
    for x in range(15, 19):
        px(img, x, 22, C("brick", 0) if x in (15, 18) else C("brick", 3))
        px(img, x, 23, C("brick", 0))
    px(img, 16, 22, C("yellow", 4))  # brass rivet

    # 6. Pale wooden lid set aside, leaning at bottom-right (x = 21..30, y = 18..28)
    lid_cx, lid_cy = 25.6, 23.3
    lid_rx, lid_ry = 3.7, 5.1
    ang = math.radians(-14.0)
    cos_a, sin_a = math.cos(ang), math.sin(ang)

    # Back thickness rim shifted +1px right
    for y in range(17, 30):
        for x in range(21, 31):
            dx = (x - (lid_cx + 1.0)) * cos_a + (y - lid_cy) * sin_a
            dy = -(x - (lid_cx + 1.0)) * sin_a + (y - lid_cy) * cos_a
            if (dx / lid_rx) ** 2 + (dy / lid_ry) ** 2 <= 1.0:
                px(img, x, y, C("cedar", 0))

    # Pale lid front face
    for y in range(17, 30):
        for x in range(21, 31):
            dx = (x - lid_cx) * cos_a + (y - lid_cy) * sin_a
            dy = -(x - lid_cx) * sin_a + (y - lid_cy) * cos_a
            d2 = (dx / lid_rx) ** 2 + (dy / lid_ry) ** 2
            if d2 <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - lid_cx) * cos_a + (ny - lid_cy) * sin_a
                    ndy = -(nx - lid_cx) * sin_a + (ny - lid_cy) * cos_a
                    if (ndx / lid_rx) ** 2 + (ndy / lid_ry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    px(img, x, y, C("cedar", 0))
                else:
                    if abs(dx - 0.3) < 0.45:
                        px(img, x, y, C("cedar", 3))  # plank seam
                    elif dx + dy * 0.5 < -0.6:
                        px(img, x, y, C("cedar", 6))
                    elif dx + dy * 0.5 < 1.2:
                        px(img, x, y, C("cedar", 5))
                    else:
                        px(img, x, y, C("cedar", 4))

    # Small wooden grip cleat in center of leaning lid
    vline(img, 25, 22, 25, C("cedar", 6))
    vline(img, 26, 22, 25, C("cedar", 2))
    px(img, 25, 21, C("cedar", 1))
    px(img, 26, 26, C("cedar", 0))

    return img


def draw_kettle_windshield() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows (under curved windscreen and campfire hearth)
    fill_ellipse(img, 15.5, 27.0, 11.2, 3.2, C("asphalt", 1))
    fill_ellipse(img, 15.5, 26.8, 8.8, 2.2, C("asphalt", 0))

    # Wing ground contact shadow strips
    for x in range(2, 10):
        yb = 19 + int(round((9 - x) * 5.0 / 7.0))
        px(img, x, yb + 1, C("asphalt", 1))
    for x in range(21, 30):
        yb = 19 + int(round((x - 21) * 5.0 / 8.0))
        px(img, x, yb + 1, C("asphalt", 1))

    # 2. Three-panel folding metal windscreen curving BEHIND campfire & kettle
    # Center-back panel (x = 9..21, y = 3..19) - highest flat edge in back, zero cat-ear peaks
    hline(img, 9, 21, 3, C("steel", 0))
    hline(img, 10, 15, 4, C("steel", 6))  # 3/4 top thickness lip
    hline(img, 16, 20, 4, C("steel", 5))
    hline(img, 9, 21, 19, C("steel", 0))

    for y in range(5, 19):
        for x in range(10, 21):
            col = C("steel", 3) if (x + y < 29) else C("steel", 2)
            # Stamped recessed inner rectangle (x = 11..19, y = 6..16)
            if y == 6 and 11 <= x <= 19:
                col = C("steel", 1)
            elif x == 11 and 6 <= y <= 16:
                col = C("steel", 1)
            elif y == 16 and 12 <= x <= 19:
                col = C("steel", 4)
            elif x == 19 and 7 <= y <= 16:
                col = C("steel", 4)
            px(img, x, y, col)

    # Left folding wing panel (x = 2..8): slopes DOWNWARD from back hinge (y=3) to front-left (y=8)
    for x in range(2, 9):
        d = 9 - x
        yt = 3 + int(round(d * 5.0 / 7.0))
        yb = yt + 16
        if x == 2:
            vline(img, x, yt, yb, C("steel", 0))
            continue
        px(img, x, yt, C("steel", 0))
        px(img, x, yt + 1, C("steel", 5))  # 3/4 top edge thickness
        px(img, x, yb, C("steel", 0))
        for y in range(yt + 2, yb):
            if x == 3:
                col = C("steel", 4)  # lit outer edge bevel
            else:
                # Inner face turned away from top-left light
                col = C("steel", 2) if y < yt + 10 else C("steel", 1)
                # Stamped recessed panel border
                if x == 4 and (yt + 3 <= y <= yb - 3):
                    col = C("steel", 0)
                elif y == yt + 3 and (4 <= x <= 7):
                    col = C("steel", 0)
                elif x == 7 and (yt + 4 <= y <= yb - 3):
                    col = C("steel", 3)
                # Subtle warm fire bounce near bottom-inner edge
                if x >= 6 and y >= yb - 4:
                    col = C("rooftile", 2)
            px(img, x, y, col)

    # Right folding wing panel (x = 22..29): slopes DOWNWARD from back hinge (y=3) to front-right (y=8)
    for x in range(22, 30):
        d = x - 21
        yt = 3 + int(round(d * 5.0 / 8.0))
        yb = yt + 16
        if x == 29:
            vline(img, x, yt, yb, C("steel", 0))
            continue
        px(img, x, yt, C("steel", 0))
        px(img, x, yt + 1, C("steel", 5) if x < 27 else C("steel", 4))  # 3/4 top edge thickness
        px(img, x, yb, C("steel", 0))
        for y in range(yt + 2, yb):
            # Inner face turned directly toward top-left light
            col = C("steel", 4) if (y < yt + 10 and x < 27) else C("steel", 3)
            if x == 23 and (yt + 3 <= y <= yb - 3):
                col = C("steel", 2)
            elif y == yt + 3 and (23 <= x <= 27):
                col = C("steel", 2)
            elif x == 27 and (yt + 4 <= y <= yb - 3):
                col = C("steel", 5)
            elif y == yb - 3 and (24 <= x <= 27):
                col = C("steel", 5)
            # Warm firelight reflection on lower inner corner
            if x <= 24 and y >= yb - 4:
                col = C("brick", 3)
            px(img, x, y, col)

    # Vertical hinge rods & alternating knuckles at x = 9 and x = 21
    for hx in (9, 21):
        px(img, hx, 2, C("steel", 0))
        vline(img, hx, 3, 19, C("steel", 0))
        for ky in (4, 5, 9, 10, 14, 15):
            px(img, hx, ky, C("steel", 5) if hx == 9 else C("steel", 4))

    # 3. Forged iron suspension crossbar resting across the left & right windscreen wings (y = 6..7)
    hline(img, 5, 25, 6, C("kuro", 5))
    hline(img, 16, 25, 6, C("kuro", 4))
    hline(img, 5, 25, 7, C("kuro", 0))
    # Hooked ends over wing rims
    px(img, 4, 6, C("kuro", 0))
    px(img, 4, 7, C("kuro", 0))
    px(img, 26, 6, C("kuro", 0))
    px(img, 26, 7, C("kuro", 0))
    # Central iron pot-hook at x = 15
    px(img, 15, 7, C("kuro", 6))
    px(img, 15, 8, C("kuro", 0))
    px(img, 16, 8, C("kuro", 4))

    # 4. Campfire ash bed, crossed charred logs, and flames underneath the hanging kettle
    fill_ellipse(img, 15.0, 26.2, 6.2, 2.1, C("darkwood", 0))
    fill_ellipse(img, 15.0, 26.0, 4.0, 1.3, C("red", 2))

    # Crossed firewood logs (x = 8..22, y = 24..28)
    # Left log angling down-right
    for i, lx in enumerate(range(8, 15)):
        ly = 25 + (i // 3)
        px(img, lx, ly - 1, C("darkwood", 0))
        px(img, lx, ly, C("wood", 4) if lx < 11 else C("darkwood", 3))
        px(img, lx, ly + 1, C("wood", 2) if lx < 11 else C("red", 3))
        px(img, lx, ly + 2, C("darkwood", 0))
    # Right log angling down-left
    for i, lx in enumerate(range(22, 15, -1)):
        ly = 25 + (i // 3)
        px(img, lx, ly - 1, C("darkwood", 0))
        px(img, lx, ly, C("wood", 3) if lx > 19 else C("darkwood", 2))
        px(img, lx, ly + 1, C("wood", 1) if lx > 19 else C("orange", 3))
        px(img, lx, ly + 2, C("darkwood", 0))

    # Base flames rising from logs (y = 21..26)
    flame_pixels = [
        # Outer red tongues
        (11, 23, C("red", 2)), (11, 24, C("red", 3)), (11, 25, C("red", 2)),
        (12, 22, C("red", 3)), (19, 23, C("red", 2)), (19, 24, C("red", 3)),
        (18, 22, C("red", 3)), (18, 25, C("red", 3)),
        # Mid orange flames
        (12, 23, C("orange", 3)), (12, 24, C("orange", 4)), (12, 25, C("orange", 3)),
        (13, 22, C("orange", 4)), (13, 23, C("orange", 4)), (13, 26, C("orange", 3)),
        (17, 22, C("orange", 3)), (17, 23, C("orange", 4)), (17, 24, C("orange", 4)),
        (17, 25, C("orange", 3)), (18, 23, C("orange", 3)), (18, 24, C("orange", 3)),
        # Bright yellow inner core
        (13, 24, C("yellow", 4)), (13, 25, C("yellow", 4)),
        (14, 22, C("yellow", 4)), (14, 23, C("yellow", 5)), (14, 24, C("yellow", 5)), (14, 26, C("yellow", 4)),
        (15, 22, C("yellow", 5)), (15, 23, C("yellow", 5)), (15, 24, C("yellow", 5)), (15, 26, C("yellow", 4)),
        (16, 23, C("yellow", 4)), (16, 24, C("yellow", 5)), (16, 25, C("yellow", 4)),
        # White-hot flame heart
        (14, 25, C("cream", 6)), (15, 25, C("cream", 6)),
    ]
    for fx, fy, fcol in flame_pixels:
        px(img, fx, fy, fcol)

    # 5. Hanging wide orange copper kettle (x = 6..21, y = 8..22)
    # Arched iron bail handle hooking over (15, 8)
    bail_pts = [
        (10, 12, C("kuro", 0)), (10, 11, C("kuro", 0)), (10, 10, C("steel", 6)),
        (11, 9, C("steel", 6)), (12, 8, C("steel", 6)), (13, 8, C("steel", 5)),
        (14, 8, C("steel", 5)), (15, 8, C("steel", 6)), (16, 8, C("kuro", 5)),
        (17, 8, C("kuro", 4)), (18, 8, C("kuro", 3)), (19, 9, C("kuro", 3)),
        (20, 10, C("kuro", 2)), (20, 11, C("kuro", 0)), (20, 12, C("kuro", 0)),
        # Inner dark border of bail arch for crisp contrast against steel screen
        (11, 10, C("kuro", 0)), (12, 9, C("kuro", 0)), (13, 9, C("kuro", 0)),
        (14, 9, C("kuro", 0)), (15, 9, C("kuro", 0)), (16, 9, C("kuro", 0)),
        (17, 9, C("kuro", 0)), (18, 9, C("kuro", 0)), (19, 10, C("kuro", 0)),
    ]
    for bx, by, bcol in bail_pts:
        px(img, bx, by, bcol)

    # Curved copper kettle spout on left side (x = 6..9, y = 13..18)
    spout_pixels = [
        (6, 13, C("orange", 5)), (7, 13, C("orange", 0)),
        (5, 14, C("orange", 0)), (6, 14, C("orange", 0)), (7, 14, C("orange", 5)), (8, 14, C("orange", 0)),
        (6, 15, C("orange", 0)), (7, 15, C("orange", 4)), (8, 15, C("orange", 5)), (9, 15, C("orange", 0)),
        (7, 16, C("orange", 0)), (8, 16, C("orange", 3)), (9, 16, C("orange", 4)),
        (8, 17, C("orange", 0)), (9, 17, C("orange", 2)),
        (9, 18, C("orange", 0)),
    ]
    for sx, sy, scol in spout_pixels:
        px(img, sx, sy, scol)

    # Plump wide orange copper kettle body (cx = 15, y = 11..22)
    kettle_spans: dict[int, tuple[int, int]] = {
        11: (12, 18),
        12: (10, 20),
        13: (10, 20),
        14: (9, 21),
        15: (9, 21),
        16: (9, 21),
        17: (9, 21),
        18: (9, 21),
        19: (9, 21),
        20: (10, 20),
        21: (11, 19),
        22: (12, 18),
    }

    k_bottom: dict[int, int] = {}
    for y, (xl, xr) in kettle_spans.items():
        for x in range(xl, xr + 1):
            k_bottom[x] = max(k_bottom.get(x, y), y)

    for y in range(14, 23):
        xl, xr = kettle_spans[y]
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == k_bottom[x]:
                px(img, x, y, C("orange", 0))
                continue
            if x == 10:
                col = C("orange", 3)
            elif x in (11, 12, 13):
                col = C("orange", 5) if (x in (11, 12) and y in (16, 17)) else C("orange", 4)
            elif x in (14, 15, 16):
                col = C("orange", 3)
            elif x in (17, 18):
                col = C("orange", 2)
            else:
                col = C("orange", 1)

            # Warm firelight under-glow along bottom belly of copper kettle
            if y == 21 and 13 <= x <= 17:
                col = C("orange", 4) if x in (14, 15, 16) else C("orange", 3)

            px(img, x, y, col)

    # 3/4 Top plane of kettle: bright rolled copper oval mouth & simmering golden soup
    hline(img, 12, 18, 11, C("orange", 0))
    px(img, 10, 12, C("orange", 0))
    px(img, 11, 12, C("orange", 5))
    hline(img, 12, 18, 12, C("orange", 1))  # dark inner back wall of mouth
    px(img, 19, 12, C("orange", 3))
    px(img, 20, 12, C("orange", 0))

    px(img, 10, 13, C("kuro", 0))  # left iron bail lug
    px(img, 11, 13, C("orange", 5))
    # Simmering golden soup visible inside open oval mouth
    hline(img, 12, 15, 13, C("yellow", 4))
    hline(img, 16, 18, 13, C("yellow", 3))
    px(img, 14, 13, C("cream", 6))  # bright simmer glint
    px(img, 19, 13, C("orange", 3))
    px(img, 20, 13, C("kuro", 0))  # right iron bail lug

    # Front rolled copper rim lip (y = 14..15)
    hline(img, 11, 14, 14, C("orange", 5))
    hline(img, 15, 17, 14, C("orange", 4))
    hline(img, 18, 19, 14, C("orange", 3))
    # Subtle neck crease directly beneath front rim
    hline(img, 12, 15, 15, C("orange", 2))
    hline(img, 16, 18, 15, C("orange", 1))

    # Small flame licks kissing the bottom of the hanging kettle
    px(img, 11, 22, C("orange", 4))
    px(img, 14, 22, C("yellow", 5))
    px(img, 18, 22, C("orange", 3))

    # 6. Front ring of small 3/4 camp hearth stones (drawn in front of fire base)
    def draw_stone(sx: int, sy: int, w: int, h: int, fire_side: str) -> None:
        for yy in range(sy, sy + h):
            for xx in range(sx, sx + w):
                if xx == sx or xx == sx + w - 1 or yy == sy or yy == sy + h - 1:
                    px(img, xx, yy, C("stone", 0))
                elif yy == sy + 1:
                    px(img, xx, yy, C("stone", 5) if xx < sx + w - 2 else C("stone", 4))
                else:
                    px(img, xx, yy, C("stone", 3) if xx < sx + w - 2 else C("stone", 2))
        if fire_side == "right":
            px(img, sx + w - 2, sy + 1, C("orange", 3))
        elif fire_side == "left":
            px(img, sx + 1, sy + 1, C("orange", 2))
        elif fire_side == "top":
            px(img, sx + 1, sy + 1, C("orange", 3))

    draw_stone(7, 25, 4, 3, "right")
    draw_stone(10, 27, 4, 3, "top")
    draw_stone(17, 27, 4, 3, "top")
    draw_stone(20, 25, 4, 3, "left")

    return img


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
                raise ValueError(f"Disallowed RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-biscuit-barrel-pack": draw_biscuit_barrel_pack(),
        "fa-camp-kettle-windshield": draw_kettle_windshield(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()