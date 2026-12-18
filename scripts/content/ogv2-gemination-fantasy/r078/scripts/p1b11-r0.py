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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def line(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(img: Image.Image, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                px(img, x, y, color)


def outline_mask(
    img: Image.Image,
    mask: set[tuple[int, int]],
    outline_color: tuple[int, int, int, int],
) -> None:
    for (x, y) in mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, outline_color)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_lettuce_basket() -> Image.Image:
    """
    fa-split-head-lettuce-basket (32x32):
    Two upright romaine heads fill a low oval basket, with long pale ribs fanning
    above the rim and one carrying strap flopped forward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = RAMP["foliage"]
    crm = RAMP["cream"]
    mos = RAMP["moss"]
    ced = RAMP["cedar"]
    dwd = RAMP["darkwood"]
    stl = RAMP["steel"]
    asp = RAMP["asphalt"]

    # 1. Soft opaque contact shadow under oval basket and flopped strap
    fill_ellipse(img, 15.5, 28.0, 12.2, 2.6, asp[1])
    fill_ellipse(img, 15.5, 27.8, 10.2, 1.9, asp[0])
    hline(img, 11, 20, 30, asp[1])
    hline(img, 13, 18, 30, asp[0])

    # 2. Back rim of the low oval basket (behind lettuce)
    fill_ellipse(img, 15.5, 17.5, 13.0, 4.3, ced[0])
    fill_ellipse(img, 15.5, 17.7, 12.0, 3.4, ced[1])
    fill_ellipse(img, 15.5, 18.2, 11.2, 2.7, ced[2])

    # 3. Left upright romaine head (x=2..16, y=2..21)
    left_mask: set[tuple[int, int]] = set()
    left_lobes = [
        (5.5, 6.0, 3.3, 3.6),
        (9.5, 4.5, 3.6, 3.6),
        (13.0, 5.5, 3.0, 3.5),
        (4.5, 10.5, 2.8, 4.2),
        (9.5, 12.0, 5.6, 7.8),
        (13.5, 11.0, 3.2, 5.5),
    ]
    for cx, cy, rx, ry in left_lobes:
        for y in range(1, 22):
            for x in range(1, 17):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    left_mask.add((x, y))

    for (x, y) in left_mask:
        # Top-left lighting across left romaine head
        light_val = (14 - x) * 0.45 + (14 - y) * 0.35
        if light_val > 7.2:
            c = fol[6]
        elif light_val > 4.6:
            c = fol[5]
        elif light_val > 2.0:
            c = fol[4]
        elif light_val > -0.5:
            c = fol[3]
        else:
            c = fol[2]
        # Ruffled leaf creases
        if (x + y * 2) % 7 == 0 and y < 14 and c in (fol[4], fol[5]):
            c = fol[3]
        px(img, x, y, c)

    outline_mask(img, left_mask, fol[0])

    # Left head split inner leaf folds & long pale ribs fanning above rim
    for y in range(13, 21):
        hline(img, 8, 11, y, crm[4])
        hline(img, 8, 10, y, crm[5])
        px(img, 9, y, crm[6])
    # Fanning rib 1 (left-ward fan)
    line(img, 9, 15, 5, 5, crm[5])
    line(img, 8, 14, 5, 6, crm[6])
    line(img, 10, 14, 6, 6, mos[5])
    px(img, 4, 5, mos[5])
    # Fanning rib 2 (tall center rib)
    line(img, 9, 16, 9, 3, crm[6])
    line(img, 10, 16, 10, 4, crm[4])
    px(img, 8, 5, mos[5])
    px(img, 10, 6, mos[5])
    # Fanning rib 3 (inner-right fan)
    line(img, 10, 16, 13, 6, crm[5])
    line(img, 11, 16, 14, 7, crm[3])
    px(img, 12, 5, mos[4])
    # Inner rib shadow accents
    vline(img, 7, 11, 17, fol[3])
    vline(img, 12, 11, 17, fol[2])

    # 4. Right upright romaine head (x=15..29, y=1..21)
    right_mask: set[tuple[int, int]] = set()
    right_lobes = [
        (18.5, 5.0, 3.2, 3.6),
        (22.2, 3.8, 3.7, 3.4),
        (26.2, 6.0, 3.2, 3.8),
        (17.8, 11.0, 3.1, 5.6),
        (22.2, 12.0, 5.6, 7.8),
        (27.0, 11.0, 2.8, 4.5),
    ]
    for cx, cy, rx, ry in right_lobes:
        for y in range(0, 22):
            for x in range(15, 31):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    right_mask.add((x, y))

    for (x, y) in right_mask:
        light_val = (26 - x) * 0.45 + (13 - y) * 0.36
        if light_val > 7.5:
            c = fol[6]
        elif light_val > 4.8:
            c = fol[5]
        elif light_val > 2.2:
            c = fol[4]
        elif light_val > -0.2:
            c = fol[3]
        elif light_val > -2.4:
            c = fol[2]
        else:
            c = fol[1]
        if (x * 2 + y) % 7 == 0 and y < 14 and c in (fol[3], fol[4]):
            c = fol[2]
        px(img, x, y, c)

    outline_mask(img, right_mask, fol[0])
    # Reinforce clear separation crevice between left and right heads
    for y in range(6, 19):
        if (15, y) in right_mask:
            px(img, 15, y, fol[0])
        if (16, y) in right_mask and y > 10:
            px(img, 16, y, fol[1])

    # Right head split heart & long pale ribs fanning above rim
    for y in range(13, 21):
        hline(img, 20, 23, y, crm[3])
        hline(img, 20, 22, y, crm[5])
        px(img, 21, y, crm[6])
    # Fanning rib 1 (inner-left fan)
    line(img, 20, 15, 18, 5, crm[5])
    line(img, 19, 13, 18, 6, crm[6])
    px(img, 17, 5, mos[5])
    # Fanning rib 2 (tall central rib)
    line(img, 21, 16, 22, 3, crm[6])
    line(img, 22, 16, 23, 4, crm[4])
    px(img, 21, 4, mos[5])
    # Fanning rib 3 (rightward fan)
    line(img, 22, 16, 26, 6, crm[4])
    line(img, 23, 16, 27, 7, crm[3])
    px(img, 26, 5, mos[4])
    vline(img, 19, 11, 17, fol[2])
    vline(img, 24, 11, 17, fol[1])

    # 5. Low oval woven basket front wall (y=18..28, x=3..28)
    basket_mask: set[tuple[int, int]] = set()
    for x in range(3, 29):
        dx = (x - 15.5) / 12.8
        if abs(dx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            y_front_rim = int(round(17.5 + 3.6 * arc))
            y_bottom = int(round(19.0 + 9.2 * arc))
            for y in range(y_front_rim, y_bottom + 1):
                basket_mask.add((x, y))

    for (x, y) in sorted(basket_mask):
        # Horizontal shade gradient from top-left light to right/bottom shadow
        if x < 7:
            base_idx = 4
        elif x < 15:
            base_idx = 5
        elif x < 21:
            base_idx = 3
        elif x < 25:
            base_idx = 2
        else:
            base_idx = 1

        # Wicker weave pattern
        row_band = (y - 19) % 2
        brick_shift = ((x + (y // 2) * 2) // 2) % 2
        if row_band == 0:
            idx = min(6, base_idx + (1 if brick_shift == 0 and x < 18 else 0))
            if brick_shift == 1:
                idx = max(1, base_idx - 1)
        else:
            idx = max(1, base_idx - 1)

        if y >= 27:
            idx = max(1, idx - 1)
        px(img, x, y, ced[idx])

    outline_mask(img, basket_mask, ced[0])

    # 6. Thick rolled front basket rim (curving across front y=17..22)
    rim_mask: set[tuple[int, int]] = set()
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        if abs(dx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            yc = 17.2 + 3.6 * arc
            for y in range(int(math.floor(yc - 1.3)), int(math.ceil(yc + 1.4)) + 1):
                if y >= 17:
                    rim_mask.add((x, y))

    for (x, y) in rim_mask:
        dx = (x - 15.5) / 13.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        yc = 17.2 + 3.6 * arc
        is_top_half = y <= yc
        twist = (x + y) % 3 == 0
        if x < 15:
            idx = 6 if (is_top_half and not twist) else (5 if is_top_half else 4)
        elif x < 22:
            idx = 5 if (is_top_half and not twist) else (4 if is_top_half else 3)
        else:
            idx = 3 if is_top_half else 2
        px(img, x, y, ced[idx])

    outline_mask(img, rim_mask, ced[0])

    # 7. One carrying strap flopped forward over the front of the basket
    # Cast slight shadow onto basket front behind the flopped strap
    for x in (9, 10, 21, 22):
        for y in range(22, 27):
            if (x, y) in basket_mask:
                px(img, x, y, ced[1])
    for x in range(11, 21):
        if (x, 27) in basket_mask:
            px(img, x, 27, ced[1])

    strap_mask: set[tuple[int, int]] = set()
    # Left strap leg flopping down from (8..10, 20) to (11..13, 28)
    strap_centers = [
        (9.0, 20.0),
        (9.2, 21.5),
        (9.6, 23.0),
        (10.2, 24.5),
        (11.0, 26.0),
        (12.2, 27.4),
        (13.8, 28.4),
        (15.5, 28.7),
        (17.2, 28.4),
        (18.8, 27.4),
        (20.0, 26.0),
        (20.8, 24.5),
        (21.4, 23.0),
        (21.8, 21.5),
        (22.0, 20.0),
    ]
    for sx, sy in strap_centers:
        for y in range(int(sy - 2), int(sy + 3)):
            for x in range(int(sx - 2), int(sx + 3)):
                if (x - sx) ** 2 + (y - sy) ** 2 <= 2.1:
                    strap_mask.add((x, y))

    for (x, y) in strap_mask:
        if x < 15 and y < 28:
            c = dwd[5] if (x <= 11 and y < 26) else dwd[4]
        elif y >= 28:
            c = dwd[3] if x < 17 else dwd[2]
        else:
            c = dwd[3] if y < 24 else dwd[2]
        px(img, x, y, c)

    outline_mask(img, strap_mask, dwd[0])
    # Highlight along upper-left edge of flopped leather strap
    for x, y in ((9, 21), (9, 22), (10, 23), (10, 24), (11, 25), (12, 27), (13, 28), (14, 28), (15, 28)):
        px(img, x, y, dwd[5])
    # Two small steel mounting rivets where the strap joins the front rim
    px(img, 9, 20, stl[5])
    px(img, 22, 20, stl[4])

    return img


def draw_strawberry_kneeler() -> Image.Image:
    """
    fa-garden-strawberry-kneeler (32x16):
    Five thick ivory petals surround a raised yellow center on a flat quilted
    kneeling mat, with one green leaf forming its carrying tab.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    red = RAMP["red"]
    crm = RAMP["cream"]
    yel = RAMP["yellow"]
    fol = RAMP["foliage"]
    asp = RAMP["asphalt"]

    # 1. Opaque contact shadow beneath kneeling mat and leaf carrying tab
    hline(img, 3, 24, 14, asp[0])
    px(img, 2, 13, asp[1])
    px(img, 25, 13, asp[1])
    px(img, 3, 14, asp[1])
    px(img, 24, 14, asp[1])
    hline(img, 25, 29, 11, asp[1])
    hline(img, 26, 28, 11, asp[0])

    # 2. Green leaf carrying tab sticking out on the right side (x=24..30, y=4..10)
    leaf_rows = {
        4: (25, 27),
        5: (24, 29),
        6: (24, 30),
        7: (24, 30),
        8: (24, 29),
        9: (24, 28),
        10: (24, 27),
    }
    leaf_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in leaf_rows.items():
        for x in range(x0, x1 + 1):
            leaf_mask.add((x, y))

    for (x, y) in leaf_mask:
        if y >= 9:
            c = fol[2]
        elif y == 5:
            c = fol[6] if x <= 27 else fol[5]
        elif y == 7:
            c = fol[3]  # central leaf rib vein
        elif x <= 27:
            c = fol[5]
        else:
            c = fol[4]
        px(img, x, y, c)

    outline_mask(img, leaf_mask, fol[0])
    # Serrated leaf highlight touches
    px(img, 26, 5, fol[6])
    px(img, 28, 6, fol[5])
    hline(img, 25, 28, 7, fol[3])

    # 3. Flat quilted kneeling mat (x=1..25, y=2..13) in 3/4 top-down view
    # Top plane: y=2..9, Front cushioned face: y=10..13
    mat_mask: set[tuple[int, int]] = set()
    for y in range(2, 14):
        x0, x1 = 1, 25
        if y in (2, 13):
            x0, x1 = 3, 23
        elif y in (3, 12):
            x0, x1 = 2, 24
        for x in range(x0, x1 + 1):
            mat_mask.add((x, y))

    for (x, y) in mat_mask:
        if y <= 9:
            # Top quilted plane
            base = 4 if (x + y < 16) else 3
            # Diamond quilting seams
            is_seam = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            if is_seam:
                idx = max(1, base - 2) if x > 18 else max(2, base - 1)
            else:
                idx = base
                if ((x + y) % 4 == 2) and ((x - y) % 4 == 2) and x < 16 and y < 8:
                    idx = 5
            px(img, x, y, red[idx])
        elif y == 10:
            # Top-to-front cushion piping ridge
            is_seam = (x % 4 == 2)
            if is_seam:
                px(img, x, y, red[2])
            else:
                px(img, x, y, red[5] if x < 10 else (red[4] if x < 19 else red[3]))
        else:
            # Front vertical cushion face showing thickness & quilted puffs
            is_seam = (x % 4 == 2)
            if is_seam:
                px(img, x, y, red[1])
            else:
                if y == 11:
                    px(img, x, y, red[3] if x < 16 else red[2])
                else:
                    px(img, x, y, red[2] if x < 14 else red[1])

    outline_mask(img, mat_mask, red[0])

    # 4. Five thick ivory petals around (13, 6)
    # Draw each petal independently with its own thick bevel and outline so all 5 separate crisply
    petals = [
        # (cx, cy, rx, ry)
        (13.0, 2.8, 2.6, 2.1),   # 1. Top petal
        (8.0, 4.8, 3.0, 2.0),    # 2. Upper-left petal
        (18.0, 4.8, 3.0, 2.0),   # 3. Upper-right petal
        (9.6, 8.6, 3.0, 2.2),    # 4. Lower-left petal
        (16.4, 8.6, 3.0, 2.2),   # 5. Lower-right petal
    ]

    # Render back petals first, then front petals for natural 3/4 overlap
    for p_idx in (0, 1, 2, 3, 4):
        cx, cy, rx, ry = petals[p_idx]
        pmask: set[tuple[int, int]] = set()
        for y in range(0, 13):
            for x in range(3, 24):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    pmask.add((x, y))

        # Keep clean 1px separation notch at x=13 between lower-left and lower-right petals
        if p_idx == 3:
            pmask = {(x, y) for (x, y) in pmask if not (x >= 13 and y >= 8)}
        elif p_idx == 4:
            pmask = {(x, y) for (x, y) in pmask if not (x <= 13 and y >= 8)}

        for (x, y) in pmask:
            # Thick 3D ivory shading: bright top-left, warm front thickness lip at bottom
            if (x, y + 1) not in pmask:
                c = crm[0]
            elif (x, y + 2) not in pmask:
                # 1px thick plush front edge of each petal
                c = crm[2] if x <= cx else crm[1]
            else:
                if x <= cx and y <= cy:
                    c = crm[6]
                elif x <= cx + 1:
                    c = crm[5]
                else:
                    c = crm[4]
            px(img, x, y, c)

        outline_mask(img, pmask, crm[0])

    # Crisp dark notch between the two front lower petals
    px(img, 13, 8, crm[0])
    px(img, 13, 9, crm[0])
    px(img, 13, 10, red[2])

    # 5. Raised yellow center dome (x=10..16, y=4..8)
    center_mask: set[tuple[int, int]] = set()
    for y in range(4, 9):
        for x in range(10, 17):
            if ((x - 13.0) / 2.7) ** 2 + ((y - 6.0) / 2.0) ** 2 <= 1.0:
                center_mask.add((x, y))

    for (x, y) in center_mask:
        if x <= 12 and y <= 5:
            c = yel[5]
        elif x <= 13 and y <= 6:
            c = yel[4]
        elif y == 7 or x >= 15:
            c = yel[2]
        else:
            c = yel[3]
        px(img, x, y, c)

    outline_mask(img, center_mask, yel[0])
    # Extra pollen dome highlights & raised rim detail
    px(img, 12, 5, yel[5])
    px(img, 13, 5, yel[5])
    px(img, 14, 5, yel[4])
    px(img, 12, 6, yel[4])
    px(img, 13, 6, yel[3])
    px(img, 14, 6, yel[2])

    return img


def draw_fallen_terracotta_strawberry() -> Image.Image:
    """
    fa-fallen-terracotta-strawberry (32x16):
    A strawberry-shaped red clay jar lies on its side, with a leaf-green collar
    around its dark opening and a few large seeds impressed in the belly.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    brk = RAMP["brick"]
    fol = RAMP["foliage"]
    ink = RAMP["ink"]
    asp = RAMP["asphalt"]

    # 1. Soft opaque contact shadow under the resting clay jar
    hline(img, 4, 27, 14, asp[1])
    hline(img, 6, 24, 14, asp[0])
    hline(img, 9, 21, 13, asp[0])
    px(img, 3, 13, asp[1])
    px(img, 28, 12, asp[1])
    hline(img, 25, 27, 13, asp[1])

    # 2. Strawberry-shaped red clay jar body lying on its side (x=7..29, y=1..13)
    # Plump shoulder on left-center (x=11..17), tapering smoothly to rounded strawberry point on right (x=29)
    profile: dict[int, tuple[int, int]] = {
        7: (3, 12),
        8: (3, 12),
        9: (2, 13),
        10: (2, 13),
        11: (1, 13),
        12: (1, 13),
        13: (1, 13),
        14: (1, 13),
        15: (1, 13),
        16: (1, 13),
        17: (1, 13),
        18: (2, 13),
        19: (2, 13),
        20: (2, 13),
        21: (3, 12),
        22: (3, 12),
        23: (3, 12),
        24: (4, 11),
        25: (4, 11),
        26: (5, 11),
        27: (5, 10),
        28: (6, 10),
        29: (7, 9),
    }

    jar_mask: set[tuple[int, int]] = set()
    for x, (yt, yb) in profile.items():
        for y in range(yt, yb + 1):
            jar_mask.add((x, y))

    for x, (yt, yb) in profile.items():
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            t = (y - yt) / span  # 0.0 at top plane -> 1.0 at bottom resting belly
            # Top-left lighting across curved 3/4 terracotta form
            right_falloff = 1 if x >= 24 else 0
            if t < 0.22:
                idx = max(3, 5 - right_falloff)
            elif t < 0.36:
                idx = 6 if (11 <= x <= 21) else max(4, 5 - right_falloff)
            elif t < 0.54:
                idx = max(3, 4 - right_falloff)
            elif t < 0.74:
                idx = 3 if x < 25 else 2
            elif t < 0.88:
                idx = 2
            else:
                idx = 1
            px(img, x, y, brk[idx])

    outline_mask(img, jar_mask, brk[0])

    # 3. Large seeds impressed (stamped inward) in the terracotta belly
    # Top-left recessed dark pit + warm lit bottom-right clay bevel lip
    seed_positions = [
        (14, 4),
        (19, 3),
        (14, 9),
        (19, 8),
        (24, 6),
    ]
    for sx, sy in seed_positions:
        # Teardrop pit (3px wide, 2px tall tapering right)
        px(img, sx, sy, brk[0])
        px(img, sx + 1, sy, brk[1])
        px(img, sx, sy + 1, brk[1])
        px(img, sx + 1, sy + 1, brk[2])
        px(img, sx + 2, sy + 1, brk[1])
        # Sunlit bottom-right bevel edge of impression
        if (sx + 1, sy + 2) in jar_mask and sy + 2 < profile[sx + 1][1]:
            px(img, sx + 1, sy + 2, brk[5])
        if (sx + 2, sy + 2) in jar_mask and sy + 2 < profile[sx + 2][1]:
            px(img, sx + 2, sy + 2, brk[6] if sy < 7 else brk[5])
        if (sx + 3, sy + 1) in jar_mask and sx + 3 < 28:
            px(img, sx + 3, sy + 1, brk[5])

    # 4. Leaf-green calyx collar wrapping the jar's left mouth & shoulder (x=2..13, y=1..13)
    collar_mask: set[tuple[int, int]] = set()
    # Elliptical mouth ring
    for y in range(2, 14):
        for x in range(2, 10):
            if ((x - 5.5) / 3.6) ** 2 + ((y - 7.5) / 5.6) ** 2 <= 1.0:
                collar_mask.add((x, y))

    # Pointed strawberry calyx leaves extending right over the clay shoulder
    calyx_leaves = [
        # Top sepal leaf pointing right (y=1..3, tip at x=12)
        [(7, 1), (8, 1), (9, 1), (10, 2), (11, 2), (12, 2), (7, 2), (8, 2), (9, 2), (8, 3), (9, 3), (10, 3)],
        # Upper-mid sepal leaf pointing right (y=4..7, tip at x=12)
        [(8, 4), (9, 4), (8, 5), (9, 5), (10, 5), (11, 5), (8, 6), (9, 6), (10, 6), (11, 6), (12, 6), (8, 7), (9, 7)],
        # Lower-front sepal leaf pointing right (y=8..11, tip at x=12)
        [(8, 8), (9, 8), (8, 9), (9, 9), (10, 9), (11, 9), (8, 10), (9, 10), (10, 10), (11, 10), (12, 10), (8, 11), (9, 11)],
        # Bottom sepal tuck (y=12..13)
        [(6, 12), (7, 12), (8, 12), (9, 12), (10, 12), (6, 13), (7, 13), (8, 13)],
    ]
    for pts in calyx_leaves:
        for pt in pts:
            collar_mask.add(pt)

    for (x, y) in collar_mask:
        if y <= 3:
            c = fol[6] if x <= 9 else fol[5]
        elif y <= 6:
            c = fol[5] if x <= 10 else fol[4]
        elif y <= 9:
            c = fol[4] if x <= 9 else fol[3]
        elif y <= 11:
            c = fol[3] if x <= 8 else fol[2]
        else:
            c = fol[2] if x <= 7 else fol[1]
        px(img, x, y, c)

    outline_mask(img, collar_mask, fol[0])
    # Leaf highlights and rib details on the green collar
    hline(img, 5, 10, 2, fol[6])
    hline(img, 8, 10, 5, fol[5])
    px(img, 9, 5, fol[6])
    hline(img, 8, 10, 9, fol[4])
    # Small shadow cast by calyx tips onto clay shoulder
    for sx, sy in ((12, 3), (13, 6), (12, 7), (12, 11)):
        if (sx, sy) in jar_mask and (sx, sy) not in collar_mask:
            px(img, sx, sy, brk[2] if sy < 8 else brk[1])

    # 5. Dark hollow jar opening inside the green collar (3/4 view ellipse x=3..7, y=4..11)
    opening_pts: set[tuple[int, int]] = set()
    for y in range(4, 12):
        for x in range(3, 8):
            if ((x - 5.2) / 2.0) ** 2 + ((y - 7.6) / 3.6) ** 2 <= 1.0:
                opening_pts.add((x, y))

    for (x, y) in opening_pts:
        if y >= 10 and x >= 5:
            # Subtle inner lower terracotta throat catching faint ambient light
            px(img, x, y, brk[1])
        elif y == 9 and x == 6:
            px(img, x, y, brk[0])
        elif x == 4 and y <= 6:
            px(img, x, y, ink[0])
        else:
            px(img, x, y, ink[0] if y <= 8 else brk[0])

    # Clean green inner lip highlight on the left/top rim of the mouth
    px(img, 3, 5, fol[5])
    px(img, 3, 6, fol[5])
    px(img, 3, 7, fol[4])
    px(img, 3, 8, fol[4])
    px(img, 4, 4, fol[5])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-head-lettuce-basket", (32, 32), draw_lettuce_basket()),
        ("fa-garden-strawberry-kneeler", (32, 16), draw_strawberry_kneeler()),
        ("fa-fallen-terracotta-strawberry", (32, 16), draw_fallen_terracotta_strawberry()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()