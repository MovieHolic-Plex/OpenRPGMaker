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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def draw_candied_slice_horizontal(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, th: int, is_top: bool
) -> None:
    w, h = img.size
    in_cyl = set()
    in_top = set()
    for y in range(h):
        for x in range(w):
            d_top = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d_top <= 1.0:
                in_top.add((x, y))
                in_cyl.add((x, y))
            else:
                for off in range(1, th + 1):
                    if math.hypot((x - cx) / rx, (y - (cy + off)) / ry) <= 1.0:
                        in_cyl.add((x, y))
                        break

    # 1. Thick candied peel cylinder side wall
    for (x, y) in in_cyl:
        if (x, y) in in_top:
            continue
        is_edge = any(
            (x + dx, y + dy) not in in_cyl for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, PAL["orange"][0])
        else:
            nx = (x - cx) / rx
            if nx < -0.45:
                col = PAL["orange"][4]
            elif nx < 0.05:
                col = PAL["orange"][3]
            elif nx < 0.50:
                col = PAL["orange"][2]
            else:
                col = PAL["orange"][1]
            if -0.35 < nx < -0.05 and y == int(round(cy + ry + 1)):
                col = PAL["orange"][5]
            px(img, x, y, col)

    # 2. Top cross-section face
    for (x, y) in in_top:
        out_cyl = any(
            (x + dx, y + dy) not in in_cyl for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        out_top = any(
            (x + dx, y + dy) not in in_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        r = math.hypot(dx, dy)

        if out_cyl:
            px(img, x, y, PAL["orange"][0])
        elif out_top:
            # Front lip transitioning to slice's own thick candied rind
            if dx < -0.1:
                px(img, x, y, PAL["orange"][5])
            elif dx < 0.45:
                px(img, x, y, PAL["orange"][4])
            else:
                px(img, x, y, PAL["orange"][3])
        elif r >= 0.68:
            # Pale pith rim
            px(img, x, y, PAL["cream"][5] if dx + dy < 0.2 else PAL["yellow"][4])
        elif r < 0.22:
            px(img, x, y, PAL["cream"][6])
        else:
            ang = (math.atan2(dy, dx) + math.pi) % (math.pi / 3.0)
            if ang < 0.34:
                px(img, x, y, PAL["yellow"][5] if is_top else PAL["cream"][5])
            else:
                if dx + dy < -0.25:
                    col = PAL["orange"][5] if is_top else PAL["orange"][4]
                elif dx + dy < 0.35:
                    col = PAL["orange"][4] if is_top else PAL["orange"][3]
                else:
                    col = PAL["orange"][3] if is_top else PAL["orange"][2]
                px(img, x, y, col)

    if is_top:
        px(img, int(round(cx - 2)), int(round(cy - 1)), PAL["white"][6])
        px(img, int(round(cx + 2)), int(round(cy)), PAL["orange"][5])


def make_candied_orange_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadow under square white board
    hline(img, 4, 27, 28, PAL["pavement"][0])
    px(img, 3, 28, PAL["pavement"][1])
    px(img, 28, 28, PAL["pavement"][1])
    px(img, 29, 28, PAL["pavement"][1])
    hline(img, 5, 26, 29, PAL["pavement"][1])
    for y in range(19, 28):
        px(img, 29, y, PAL["pavement"][1])
    px(img, 28, 27, PAL["pavement"][0])

    # Square white board in strict 3/4 top-down view
    hline(img, 5, 26, 13, PAL["white"][0])
    for y in range(14, 24):
        xl = 4 if y < 19 else 3
        xr = 27 if y < 19 else 28
        px(img, xl, y, PAL["white"][0])
        px(img, xr, y, PAL["white"][0])
        for x in range(xl + 1, xr):
            s = x + y
            if s <= 27:
                col = PAL["white"][6]
            elif s <= 39:
                col = PAL["white"][5]
            else:
                col = PAL["white"][4]
            px(img, x, y, col)
    hline(img, 20, 24, 16, PAL["white"][4])
    hline(img, 5, 8, 21, PAL["white"][3])

    # Front lip bevel & 3px board front face
    px(img, 3, 24, PAL["white"][0])
    px(img, 28, 24, PAL["white"][0])
    hline(img, 4, 17, 24, PAL["white"][6])
    hline(img, 18, 27, 24, PAL["white"][4])

    for y, c_left, c_right, split in (
        (25, PAL["white"][3], PAL["white"][2], 17),
        (26, PAL["white"][2], PAL["white"][1], 15),
    ):
        px(img, 3, y, PAL["white"][0])
        px(img, 28, y, PAL["white"][0])
        hline(img, 4, split, y, c_left)
        hline(img, split + 1, 27, y, c_right)

    hline(img, 4, 27, 27, PAL["white"][0])

    # Board cast shadow & sticky candied glaze drops
    for y in range(18, 24):
        for x in range(5, 27):
            d1 = math.hypot((x - 12.5) / 7.2, (y - 20.8) / 2.8)
            d2 = math.hypot((x - 20.2) / 5.6, (y - 21.4) / 2.3)
            d = min(d1, d2)
            if d < 0.72:
                px(img, x, y, PAL["white"][1])
            elif d <= 1.0:
                px(img, x, y, PAL["white"][2])

    px(img, 5, 22, PAL["orange"][4])
    px(img, 6, 22, PAL["yellow"][4])
    px(img, 24, 22, PAL["orange"][3])
    px(img, 25, 22, PAL["orange"][4])

    # Short leaning stack of 4 thick candied orange slices
    slices = [
        (12.5, 18.0, 6.3, 3.3, 3, False),
        (11.4, 14.7, 6.2, 3.3, 3, False),
        (10.3, 11.4, 6.1, 3.2, 3, False),
        (9.3, 8.0, 6.0, 3.2, 3, True),
    ]
    for cx, cy, rx, ry, th, is_top in slices:
        draw_candied_slice_horizontal(img, cx, cy, rx, ry, th, is_top)

    # Ambient occlusion shadow on right side of stack behind propped slice
    for y in range(11, 22):
        for x in range(13, 17):
            if math.hypot((x - 18.8) / 5.4, (y - 15.6) / 5.8) <= 1.12:
                cur = img.getpixel((x, y))
                if cur in (PAL["orange"][2], PAL["orange"][3], PAL["orange"][4]):
                    px(img, x, y, PAL["orange"][1])

    # Upright propped candied orange slice showing bright radial segments
    ucx, ucy, urx, ury = 20.0, 16.0, 5.4, 5.8
    bcx, bcy = 18.4, 15.0
    in_back = set()
    in_front = set()
    for y in range(8, 25):
        for x in range(12, 28):
            if math.hypot((x - ucx) / urx, (y - ucy) / ury) <= 1.0:
                in_front.add((x, y))
            if (
                math.hypot((x - bcx) / urx, (y - bcy) / ury) <= 1.0
                or math.hypot((x - 19.2) / urx, (y - 15.5) / ury) <= 1.0
            ):
                in_back.add((x, y))
    in_union = in_back | in_front

    # Back 3D rind thickness of upright slice
    for (x, y) in in_back - in_front:
        is_edge = any(
            (x + dx, y + dy) not in in_union for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, PAL["orange"][0])
        else:
            s = (x - ucx) + (y - ucy)
            if s < -3:
                px(img, x, y, PAL["orange"][4])
            elif s < 1:
                px(img, x, y, PAL["orange"][3])
            else:
                px(img, x, y, PAL["orange"][2])

    # Crisp 6-spoke pith pattern inside the 7x7 upright interior
    pith_spokes = {
        (17, 16), (18, 16), (19, 16), (21, 16), (22, 16), (23, 16),
        (19, 15), (19, 14), (18, 13),
        (21, 15), (21, 14), (22, 13),
        (19, 17), (19, 18), (18, 19),
        (21, 17), (21, 18), (22, 19),
    }

    for (x, y) in in_front:
        out_union = any(
            (x + dx, y + dy) not in in_union for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        out_front = any(
            (x + dx, y + dy) not in in_front for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = (x - ucx) / urx
        dy = (y - ucy) / ury
        r = math.hypot(dx, dy)

        if out_union:
            px(img, x, y, PAL["orange"][0])
        elif out_front:
            px(img, x, y, PAL["orange"][5] if dx + dy < -0.2 else PAL["orange"][4])
        elif r >= 0.68:
            if dx + dy < -0.25:
                px(img, x, y, PAL["cream"][6])
            elif dx + dy < 0.35:
                px(img, x, y, PAL["cream"][5])
            else:
                px(img, x, y, PAL["cream"][4])
        elif (x, y) == (20, 16):
            px(img, x, y, PAL["white"][6])
        elif (x, y) in pith_spokes:
            px(img, x, y, PAL["cream"][5] if dx + dy < 0.2 else PAL["yellow"][4])
        else:
            # Bright glossy candied orange segments
            if dx + dy < -0.35:
                col = PAL["yellow"][5]
            elif dx + dy < 0.05:
                col = PAL["orange"][5]
            elif dx + dy < 0.45:
                col = PAL["orange"][4]
            else:
                col = PAL["orange"][3]
            px(img, x, y, col)

    # Candied sugar crystal highlights on upright segments
    px(img, 18, 14, PAL["white"][6])
    px(img, 20, 13, PAL["yellow"][5])
    px(img, 22, 15, PAL["orange"][5])

    return img


def draw_round_roll(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    pts = set()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            if math.hypot((x - cx) / rx, (y - cy) / ry) <= 1.0:
                pts.add((x, y))

    for (x, y) in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, PAL["floorwood"][0])
        else:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            lit = -0.55 * nx - 0.70 * ny
            if lit > 0.42:
                col = PAL["yellow"][5]
            elif lit > 0.12:
                col = PAL["yellow"][4]
            elif lit > -0.22:
                col = PAL["orange"][4]
            elif lit > -0.50:
                col = PAL["orange"][3]
            else:
                col = PAL["floorwood"][2]
            px(img, x, y, col)


def make_ribboned_cornucopia_loaf() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadow
    hline(img, 3, 28, 15, PAL["asphalt"][0])
    px(img, 2, 15, PAL["asphalt"][1])
    px(img, 29, 15, PAL["asphalt"][1])
    px(img, 29, 14, PAL["asphalt"][0])
    px(img, 30, 13, PAL["asphalt"][1])

    # Dark wooden board in 3/4 top-down view
    hline(img, 3, 27, 6, PAL["darkwood"][0])
    for y in range(7, 12):
        xl = 2 if y < 9 else 1
        xr = 28 if y < 9 else 29
        px(img, xl, y, PAL["darkwood"][0])
        px(img, xr, y, PAL["darkwood"][0])
        for x in range(xl + 1, xr):
            col = PAL["darkwood"][4] if (x + y < 20) else PAL["darkwood"][3]
            px(img, x, y, col)

    # Wood grain & cast shadow on dark board
    hline(img, 22, 26, 7, PAL["darkwood"][4])
    hline(img, 4, 8, 8, PAL["darkwood"][5])
    for y in range(8, 12):
        for x in range(4, 28):
            if (5 <= x <= 20 and y >= 9) or (19 <= x <= 27 and y >= 8):
                px(img, x, y, PAL["darkwood"][1] if y >= 10 else PAL["darkwood"][2])

    # Board front bevel & front face
    px(img, 1, 12, PAL["darkwood"][0])
    px(img, 29, 12, PAL["darkwood"][0])
    hline(img, 2, 15, 12, PAL["darkwood"][4])
    hline(img, 16, 28, 12, PAL["darkwood"][3])

    px(img, 1, 13, PAL["darkwood"][0])
    px(img, 29, 13, PAL["darkwood"][0])
    hline(img, 2, 16, 13, PAL["darkwood"][2])
    hline(img, 17, 28, 13, PAL["darkwood"][1])

    hline(img, 2, 28, 14, PAL["darkwood"][0])

    # Curved golden cornucopia loaf with narrow tip curled back
    spine = [
        (8.3, 3.1, 1.15, 1.10),
        (7.2, 2.1, 1.20, 1.15),
        (5.6, 2.1, 1.30, 1.20),
        (4.3, 3.2, 1.45, 1.35),
        (3.8, 4.9, 1.65, 1.55),
        (4.5, 6.7, 1.90, 1.80),
        (6.2, 8.0, 2.20, 2.15),
        (8.5, 8.6, 2.50, 2.55),
        (11.0, 8.4, 2.75, 2.95),
        (13.6, 7.9, 2.90, 3.55),
        (16.0, 7.3, 2.85, 4.15),
        (18.0, 7.0, 2.55, 4.65),
    ]

    dense_spine = []
    for i in range(len(spine) - 1):
        x0, y0, rx0, ry0 = spine[i]
        x1, y1, rx1, ry1 = spine[i + 1]
        for s in range(6):
            t = s / 6.0
            dense_spine.append((
                x0 + (x1 - x0) * t,
                y0 + (y1 - y0) * t,
                rx0 + (rx1 - rx0) * t,
                ry0 + (ry1 - ry0) * t,
            ))
    dense_spine.append(spine[-1])

    loaf_pts = {}
    for y in range(16):
        for x in range(23):
            best_d = 99.0
            best_node = None
            for sx, sy, srx, sry in dense_spine:
                d = math.hypot((x - sx) / srx, (y - sy) / sry)
                if d <= 1.0 and d < best_d:
                    best_d = d
                    best_node = (sx, sy, srx, sry)
            if best_node is not None:
                loaf_pts[(x, y)] = best_node

    for (x, y), (sx, sy, srx, sry) in loaf_pts.items():
        is_edge = any(
            (x + dx, y + dy) not in loaf_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, PAL["floorwood"][0])
        else:
            ny = (y - sy) / max(sry, 1.0)
            rib_groove = ((x + (y // 3)) % 3 == 0) and (7 <= x <= 16)
            if ny < -0.42:
                col = PAL["yellow"][5] if not rib_groove else PAL["orange"][4]
            elif ny < -0.05:
                col = PAL["yellow"][4] if not rib_groove else PAL["orange"][3]
            elif ny < 0.35:
                col = PAL["orange"][4] if not rib_groove else PAL["floorwood"][3]
            elif ny < 0.68:
                col = PAL["orange"][3] if not rib_groove else PAL["floorwood"][2]
            else:
                col = PAL["floorwood"][2]
            px(img, x, y, col)

    # Festive crimson ribbon tied around waist of cornucopia
    for y in range(5, 12):
        for x in (11, 12):
            if (x, y) in loaf_pts:
                is_edge = any(
                    (x + dx, y + dy) not in loaf_pts
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    px(img, x, y, PAL["red"][0])
                elif y <= 6:
                    px(img, x, y, PAL["red"][4])
                elif y <= 8:
                    px(img, x, y, PAL["red"][3])
                else:
                    px(img, x, y, PAL["red"][2])
    # Small ribbon bow knot on top
    px(img, 10, 4, PAL["red"][0])
    px(img, 13, 4, PAL["red"][0])
    px(img, 11, 4, PAL["red"][5])
    px(img, 12, 4, PAL["red"][4])
    px(img, 11, 5, PAL["red"][3])
    px(img, 12, 5, PAL["red"][0])

    # Flared open end braided collar & hollow toasted interior
    mouth_pts = set()
    for y in range(2, 13):
        for x in range(16, 22):
            if math.hypot((x - 18.6) / 2.4, (y - 7.0) / 4.8) <= 1.0:
                mouth_pts.add((x, y))

    for (x, y) in mouth_pts:
        is_edge = any(
            (x + dx, y + dy) not in (mouth_pts | set(loaf_pts.keys()))
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        d_inner = math.hypot((x - 19.1) / 1.5, (y - 7.1) / 3.4)
        if is_edge:
            px(img, x, y, PAL["floorwood"][0])
        elif d_inner <= 1.0:
            px(img, x, y, PAL["floorwood"][0] if x >= 19 else PAL["floorwood"][1])
        else:
            if y <= 4:
                px(img, x, y, PAL["yellow"][4])
            elif y <= 7:
                px(img, x, y, PAL["orange"][4])
            elif y <= 9:
                px(img, x, y, PAL["orange"][3])
            else:
                px(img, x, y, PAL["floorwood"][3])

    # Three round golden rolls spilling from the flared open end
    draw_round_roll(img, 21.8, 5.2, 2.6, 2.3)
    draw_round_roll(img, 26.2, 8.0, 2.7, 2.4)
    draw_round_roll(img, 21.8, 9.6, 2.8, 2.4)

    return img


def draw_stitched_ball(
    img: Image.Image,
    cx: float,
    cy: float,
    r: float,
    ramp: list[tuple[int, int, int, int]],
    shade_indices: tuple[int, int, int, int, int, int],
    seam_pixels: list[tuple[int, int]],
    stitch_pixels: list[tuple[int, int]],
) -> None:
    o_idx, s1, s2, s3, s4, s5 = shade_indices
    pts = set()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            if math.hypot(x - cx, y - cy) <= r:
                pts.add((x, y))

    lx, ly, lz = -0.52, -0.58, 0.63
    for (x, y) in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, ramp[o_idx])
        else:
            nx = (x - cx) / r
            ny = (y - cy) / r
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            dot = nx * lx + ny * ly + nz * lz
            if dot > 0.88:
                col = ramp[s5]
            elif dot > 0.58:
                col = ramp[s4]
            elif dot > 0.22:
                col = ramp[s3]
            elif dot > -0.15:
                col = ramp[s2]
            else:
                col = ramp[s1]
            px(img, x, y, col)

    for (sx, sy) in seam_pixels:
        if (sx, sy) in pts:
            px(img, sx, sy, ramp[s1])

    for (tx, ty) in stitch_pixels:
        if (tx, ty) in pts:
            lit = (tx - cx) + (ty - cy) < 1.5
            px(img, tx, ty, PAL["cream"][6] if lit else PAL["cream"][4])


def make_leather_ball_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under triangular cradle
    hline(img, 3, 28, 29, PAL["pavement"][0])
    px(img, 2, 29, PAL["pavement"][1])
    px(img, 29, 29, PAL["pavement"][1])
    hline(img, 5, 26, 30, PAL["pavement"][1])
    for y in range(21, 29):
        px(img, 30, y, PAL["pavement"][1])

    # Dark interior hollow of triangular wooden cradle
    draw.polygon(
        [(15, 4), (4, 20), (4, 27), (27, 27), (27, 20), (16, 4)],
        fill=PAL["darkwood"][1],
    )
    for y in (16, 20, 25):
        hline(img, 6, 25, y, PAL["wood"][1])

    # Inner wooden cheeks of the two converging triangular side walls
    draw.polygon([(15, 4), (4, 19), (4, 24), (15, 9)], fill=PAL["wood"][2])
    draw.polygon([(16, 4), (27, 19), (27, 24), (16, 9)], fill=PAL["wood"][4])
    draw.line([(15, 8), (5, 22)], fill=PAL["wood"][1])
    draw.line([(16, 8), (26, 22)], fill=PAL["wood"][3])

    # Outer side edges of the angled side walls
    draw.polygon([(14, 3), (2, 19), (2, 22), (14, 6)], fill=PAL["wood"][4], outline=PAL["wood"][0])
    draw.polygon([(17, 3), (29, 19), (29, 22), (17, 6)], fill=PAL["wood"][2], outline=PAL["wood"][0])

    # Slanted 3/4 top planes of the triangular left and right wooden rails
    draw.polygon([(14, 3), (16, 4), (5, 19), (2, 19)], fill=PAL["wood"][6], outline=PAL["wood"][0])
    draw.line([(14, 4), (3, 18)], fill=PAL["wood"][5])
    draw.polygon([(17, 3), (15, 4), (26, 19), (29, 19)], fill=PAL["wood"][5], outline=PAL["wood"][0])
    draw.line([(17, 4), (28, 18)], fill=PAL["wood"][4])

    # Back apex wooden corner post top cap
    hline(img, 14, 17, 2, PAL["wood"][0])
    for y in (3, 4):
        px(img, 13, y, PAL["wood"][0])
        px(img, 18, y, PAL["wood"][0])
        hline(img, 14, 17, y, PAL["wood"][6] if y == 3 else PAL["wood"][5])
    hline(img, 14, 17, 5, PAL["wood"][0])

    # Larger red stitched leather ball rising above the low front rail
    red_seams = [
        (18, 7), (17, 8), (17, 9), (16, 10), (15, 11), (14, 12), (12, 13), (11, 13),
        (17, 11), (18, 12), (19, 13), (20, 14),
    ]
    red_stitches = [
        (16, 8), (18, 9), (15, 10), (13, 11), (14, 13), (11, 12),
        (18, 11), (17, 12), (20, 13), (19, 14),
    ]
    draw_stitched_ball(
        img,
        cx=15.5,
        cy=11.5,
        r=6.3,
        ramp=PAL["red"],
        shade_indices=(0, 1, 2, 3, 4, 5),
        seam_pixels=red_seams,
        stitch_pixels=red_stitches,
    )

    # Two tan stitched leather balls sitting side-by-side below
    left_tan_seams = [(8, 15), (9, 16), (10, 17), (11, 18), (12, 19)]
    left_tan_stitches = [(9, 15), (8, 17), (11, 17), (10, 19), (13, 19)]
    draw_stitched_ball(
        img,
        cx=10.5,
        cy=18.2,
        r=4.8,
        ramp=PAL["cha"],
        shade_indices=(0, 2, 4, 5, 6, 7),
        seam_pixels=left_tan_seams,
        stitch_pixels=left_tan_stitches,
    )

    right_tan_seams = [(22, 15), (21, 16), (20, 17), (19, 18), (19, 19)]
    right_tan_stitches = [(21, 15), (22, 17), (19, 17), (20, 19)]
    draw_stitched_ball(
        img,
        cx=20.5,
        cy=18.2,
        r=4.8,
        ramp=PAL["cha"],
        shade_indices=(0, 2, 4, 5, 6, 7),
        seam_pixels=right_tan_seams,
        stitch_pixels=right_tan_stitches,
    )

    # Low front wooden rail (3/4 top plane at y=21, front face y=22..23)
    hline(img, 6, 25, 20, PAL["wood"][0])
    hline(img, 6, 16, 21, PAL["wood"][6])
    hline(img, 17, 25, 21, PAL["wood"][5])
    hline(img, 6, 17, 22, PAL["wood"][4])
    hline(img, 18, 25, 22, PAL["wood"][3])
    hline(img, 10, 13, 22, PAL["wood"][5])
    hline(img, 6, 15, 23, PAL["wood"][3])
    hline(img, 16, 25, 23, PAL["wood"][2])
    hline(img, 6, 25, 24, PAL["wood"][0])

    # Open 1px cradle gap at y=25 showing dark interior & undersides of tan balls
    hline(img, 6, 25, 25, PAL["darkwood"][1])
    hline(img, 9, 12, 25, PAL["cha"][2])
    hline(img, 19, 22, 25, PAL["cha"][2])

    # Bottom wooden base sill (y=26..28)
    hline(img, 6, 16, 26, PAL["wood"][4])
    hline(img, 17, 25, 26, PAL["wood"][3])
    hline(img, 6, 15, 27, PAL["wood"][2])
    hline(img, 16, 25, 27, PAL["wood"][1])
    hline(img, 6, 25, 28, PAL["wood"][0])

    # Front-left and front-right wooden corner posts with top planes & steel rivets
    for px0, is_left in ((2, True), (26, False)):
        hline(img, px0, px0 + 3, 18, PAL["wood"][0])
        for y in (19, 20):
            px(img, px0, y, PAL["wood"][0])
            px(img, px0 + 3, y, PAL["wood"][0])
            top_col = PAL["wood"][6] if is_left else PAL["wood"][5]
            px(img, px0 + 1, y, top_col)
            px(img, px0 + 2, y, top_col)
        for y in range(21, 29):
            px(img, px0, y, PAL["wood"][0])
            px(img, px0 + 3, y, PAL["wood"][0])
            c1 = PAL["wood"][4] if is_left else PAL["wood"][3]
            c2 = PAL["wood"][3] if is_left else PAL["wood"][2]
            if y == 28:
                c1, c2 = PAL["wood"][2], PAL["wood"][1]
            px(img, px0 + 1, y, c1)
            px(img, px0 + 2, y, c2)
        hline(img, px0, px0 + 3, 29, PAL["wood"][0])
        # Steel rivet joining rail to post
        px(img, px0 + 1, 22, PAL["steel"][4])
        px(img, px0 + 1, 23, PAL["steel"][1])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-candied-orange-stack", (32, 32), make_candied_orange_stack()),
        ("fa-market-ribboned-cornucopia-loaf", (32, 16), make_ribboned_cornucopia_loaf()),
        ("fa-market-leather-ball-bin", (32, 32), make_leather_ball_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()