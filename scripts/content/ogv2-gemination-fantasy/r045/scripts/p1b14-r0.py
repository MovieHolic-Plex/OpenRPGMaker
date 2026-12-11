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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for shades in PAL.values() for rgba in shades
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def pset(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w: int, h: int, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < h:
        xa, xb = max(0, min(x1, x2)), min(w - 1, max(x1, x2))
        for x in range(xa, xb + 1):
            px[x, y] = col


def draw_dumpling(px, w: int, h: int, x0: int, y0: int) -> None:
    """Draws an 8x9 pastry-wrapped apple with 4 pinched dough corners around a brown stem."""
    grid = [
        # dy = 0: NW pinched corner peak, short brown stem tip, NE pinched corner peak
        [
            None,
            C("cha", 3),
            None,
            C("darkwood", 3),
            C("darkwood", 1),
            None,
            C("cha", 2),
            None,
        ],
        # dy = 1: rising back dough corners + wooden stem shaft
        [
            C("cha", 2),
            C("cha", 6),
            C("cha", 4),
            C("darkwood", 4),
            C("darkwood", 0),
            C("cha", 4),
            C("cha", 4),
            C("cha", 1),
        ],
        # dy = 2: saddle valley + red baked apple peeking around stem base
        [
            C("cha", 2),
            C("cha", 3),
            C("red", 3),
            C("darkwood", 2),
            C("red", 2),
            C("red", 1),
            C("cha", 2),
            C("cha", 1),
        ],
        # dy = 3: SW & SE front pinched dough corners rising around the center apple pocket
        [
            C("cha", 3),
            C("cream", 5),
            C("cha", 7),
            C("red", 4),
            C("cha", 2),
            C("cha", 6),
            C("cha", 5),
            C("cha", 1),
        ],
        # dy = 4: upper plump folded dough body with diagonal pinch seams
        [
            C("cha", 2),
            C("cha", 7),
            C("cha", 6),
            C("cha", 4),
            C("cha", 2),
            C("cha", 5),
            C("cha", 4),
            C("cha", 0),
        ],
        # dy = 5: widest golden baked pastry belly
        [
            C("cha", 2),
            C("cha", 6),
            C("cha", 6),
            C("cha", 5),
            C("cha", 4),
            C("cha", 3),
            C("cha", 3),
            C("cha", 0),
        ],
        # dy = 6: lower rounded pastry belly
        [
            C("cha", 1),
            C("cha", 5),
            C("cha", 5),
            C("cha", 4),
            C("cha", 4),
            C("cha", 3),
            C("cha", 2),
            C("cha", 0),
        ],
        # dy = 7: base tucked into cider glaze
        [
            None,
            C("cha", 2),
            C("cha", 4),
            C("cha", 3),
            C("cha", 3),
            C("cha", 2),
            C("cha", 1),
            None,
        ],
        # dy = 8: bottom contact seam
        [
            None,
            None,
            C("cha", 1),
            C("cha", 1),
            C("cha", 0),
            C("cha", 0),
            None,
            None,
        ],
    ]
    for dy, row in enumerate(grid):
        for dx, col in enumerate(row):
            if col is not None:
                pset(px, w, h, x0 + dx, y0 + dy, col)


def build_cider_apple_dumpling_pan() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Soft opaque contact shadow beneath iron plate
    hline(px, w, h, 5, 26, 15, C("ink", 0))
    pset(px, w, h, 4, 15, C("ink", 1))
    pset(px, w, h, 27, 15, C("ink", 1))
    hline(px, w, h, 3, 28, 14, C("ink", 0))

    # Low cast-iron baking plate silhouette (3/4 top-down rounded tray)
    row_spans = {
        5: (5, 26),
        6: (3, 28),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (3, 28),
        14: (5, 26),
    }
    for y, (xa, xb) in row_spans.items():
        draw.rectangle([xa, y, xb, y], fill=C("kuro", 1))

    # Forged side loop handles
    # Left handle
    pset(px, w, h, 0, 8, C("kuro", 2))
    pset(px, w, h, 1, 8, C("kuro", 5))
    pset(px, w, h, 0, 9, C("kuro", 4))
    pset(px, w, h, 1, 9, C("ink", 0))
    pset(px, w, h, 0, 10, C("kuro", 2))
    pset(px, w, h, 1, 10, C("kuro", 3))
    pset(px, w, h, 0, 11, C("kuro", 0))
    pset(px, w, h, 1, 11, C("kuro", 0))
    # Right handle
    pset(px, w, h, 30, 8, C("kuro", 3))
    pset(px, w, h, 31, 8, C("kuro", 1))
    pset(px, w, h, 30, 9, C("ink", 0))
    pset(px, w, h, 31, 9, C("kuro", 2))
    pset(px, w, h, 30, 10, C("kuro", 1))
    pset(px, w, h, 31, 10, C("kuro", 0))
    pset(px, w, h, 30, 11, C("kuro", 0))
    pset(px, w, h, 31, 11, C("kuro", 0))

    # Back & side iron rim highlights
    hline(px, w, h, 5, 26, 5, C("kuro", 1))
    hline(px, w, h, 5, 16, 6, C("kuro", 4))
    hline(px, w, h, 17, 26, 6, C("kuro", 3))
    for y in range(7, 12):
        pset(px, w, h, 2, y, C("kuro", 1))
        pset(px, w, h, 3, y, C("kuro", 5 if y <= 10 else 4))
        pset(px, w, h, 28, y, C("kuro", 2))
        pset(px, w, h, 29, y, C("kuro", 0))

    # Pan interior floor with warm baked cider syrup glaze
    for y in range(7, 12):
        for x in range(4, 28):
            if y == 7:
                pset(px, w, h, x, y, C("kuro", 1))
            elif (x + y) % 5 == 0:
                pset(px, w, h, x, y, C("orange", 2))
            elif y >= 10:
                pset(px, w, h, x, y, C("orange", 1))
            else:
                pset(px, w, h, x, y, C("orange", 0))

    # Bubbling cider syrup highlights on pan floor
    for gx, gy in [(4, 10), (11, 10), (11, 11), (20, 10), (27, 10)]:
        pset(px, w, h, gx, gy, C("orange", 3))
    pset(px, w, h, 11, 9, C("orange", 4))
    pset(px, w, h, 20, 11, C("orange", 4))

    # Three plump pastry-wrapped apples (left, right, and slightly forward center)
    draw_dumpling(px, w, h, 3, 2)
    draw_dumpling(px, w, h, 21, 2)
    draw_dumpling(px, w, h, 12, 3)

    # Low front iron baking plate rim & outer front wall overlapping base of dumplings
    hline(px, w, h, 4, 11, 12, C("kuro", 5))
    hline(px, w, h, 12, 20, 12, C("kuro", 4))
    hline(px, w, h, 21, 26, 12, C("kuro", 3))
    pset(px, w, h, 2, 12, C("kuro", 0))
    pset(px, w, h, 3, 12, C("kuro", 3))
    pset(px, w, h, 27, 12, C("kuro", 2))
    pset(px, w, h, 28, 12, C("kuro", 1))
    pset(px, w, h, 29, 12, C("kuro", 0))

    # Front iron plate thickness (y=13..14)
    pset(px, w, h, 3, 13, C("kuro", 0))
    pset(px, w, h, 4, 13, C("kuro", 1))
    hline(px, w, h, 5, 11, 13, C("kuro", 3))
    hline(px, w, h, 7, 9, 13, C("kuro", 4))
    hline(px, w, h, 12, 21, 13, C("kuro", 2))
    hline(px, w, h, 22, 26, 13, C("kuro", 1))
    pset(px, w, h, 27, 13, C("kuro", 0))
    pset(px, w, h, 28, 13, C("kuro", 0))
    hline(px, w, h, 5, 26, 14, C("kuro", 0))

    return img


def build_innkeepers_bell_stool() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cx = 13.5

    # 1. Soft opaque contact shadow under the thick oak foot
    for y in range(26, 31):
        for x in range(2, 28):
            dx = (x - 14.0) / 12.2
            dy = (y - 28.0) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                pset(px, w, h, x, y, C("ink", 0 if d2 < 0.82 else 1))

    # 2. Thick oak foot (3/4 circular/carved pedestal with top plane & chunky block feet)
    oak_cx, oak_cy = cx, 22.4
    oak_rx, oak_ry = 11.6, 3.7
    oak_depth = 5

    # Vertical front face of thick oak foot
    for x in range(2, 26):
        nx = (x - oak_cx) / oak_rx
        if abs(nx) <= 1.0:
            arc_y = oak_cy + oak_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(arc_y))
            y_bot = int(round(arc_y + oak_depth))
            # Two small carved arch cutouts at base to define thick oak feet
            in_left_arch = 8 <= x <= 9
            in_right_arch = 17 <= x <= 18
            for y in range(y_top, y_bot + 1):
                if (in_left_arch or in_right_arch) and y >= y_bot - 1:
                    pset(px, w, h, x, y, C("ink", 0))
                    continue
                if x == 2 or x == 25 or y == y_bot:
                    col = C("wood", 0)
                elif (in_left_arch or in_right_arch) and y == y_bot - 2:
                    col = C("wood", 0)
                elif y == y_top:
                    # Lit upper bevel of the oak foot front face
                    if nx < -0.25:
                        col = C("wood", 6)
                    elif nx < 0.35:
                        col = C("wood", 5)
                    else:
                        col = C("wood", 3)
                else:
                    # Vertical carved oak blocks with grain seams
                    if x in (7, 13, 19):
                        col = C("wood", 1)
                    elif nx < -0.45:
                        col = C("wood", 4)
                    elif nx < -0.05:
                        col = C("wood", 5 if y == y_top + 1 else 4)
                    elif nx < 0.45:
                        col = C("wood", 3)
                    else:
                        col = C("wood", 2 if y < y_bot - 1 else 1)
                pset(px, w, h, x, y, col)

    # Top plane of the thick oak foot
    for y in range(18, 27):
        for x in range(2, 26):
            nx = (x - oak_cx) / oak_rx
            ny = (y - oak_cy) / oak_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.86:
                    col = C("wood", 1 if (nx < 0.2 and ny < 0.0) else 0)
                else:
                    # Plank wood grain across top plane
                    if y in (20, 23):
                        col = C("wood", 3 if nx < 0.1 else 2)
                    elif nx < -0.3:
                        col = C("wood", 6 if ny < 0.2 else 5)
                    elif nx < 0.3:
                        col = C("wood", 5 if ny < 0.1 else 4)
                    else:
                        col = C("wood", 3)
                pset(px, w, h, x, y, col)

    # Dark recessed seating groove on oak foot around the bell mouth
    for y in range(19, 26):
        for x in range(3, 25):
            nx = (x - cx) / 10.1
            ny = (y - 22.0) / 3.1
            if nx * nx + ny * ny <= 1.0:
                pset(px, w, h, x, y, C("wood", 0 if ny > -0.2 else 1))

    # 3. Broad brass bell resting mouth-down (crown at top, wide flared mouth on oak foot)
    def bell_rx_at(y_base: float) -> float:
        t = max(0.0, min(1.0, (y_base - 10.0) / 11.5))
        if t < 0.55:
            return 6.3 + 2.0 * (t / 0.55)
        u = (t - 0.55) / 0.45
        return 8.3 + 1.5 * (u * u)

    # Paint bell body from crown (y=10) down to curved flared mouth (y=24)
    for x in range(4, 24):
        dx = x - cx
        # Mouth flare horizontal radius = 9.8 at y_mouth_center = 21.6
        if abs(dx) > 9.8:
            continue
        nx_mouth = dx / 9.8
        y_mouth_front = int(round(21.6 + 2.6 * math.sqrt(max(0.0, 1.0 - nx_mouth * nx_mouth))))

        for y in range(10, y_mouth_front + 1):
            rx = bell_rx_at(float(y - 1.2))
            if abs(dx) > rx:
                continue
            nx = dx / rx
            curve_drop = 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_waist_groove = int(round(14.6 + curve_drop))
            y_waist_bead = y_waist_groove + 1

            is_edge = (abs(dx) >= rx - 0.95) or (x == 4) or (x == 23)
            dist_from_lip = y_mouth_front - y

            if is_edge or dist_from_lip == 0:
                col = C("yellow", 0)
            elif dist_from_lip == 1:
                # Thick flared brass mouth rim highlight
                if -0.68 <= nx <= -0.15:
                    col = C("yellow", 5)
                elif nx < 0.25:
                    col = C("yellow", 4)
                elif nx < 0.65:
                    col = C("yellow", 2)
                else:
                    col = C("yellow", 3)
            elif dist_from_lip == 2:
                col = C("yellow", 1 if nx > 0.1 else 2)
            elif y == y_waist_groove:
                col = C("yellow", 1 if nx < 0.0 else 0)
            elif y == y_waist_bead:
                if -0.65 <= nx <= -0.1:
                    col = C("yellow", 5)
                elif nx < 0.35:
                    col = C("yellow", 4)
                else:
                    col = C("yellow", 2)
            else:
                # Smooth metallic brass reflection with right-side bounce light
                if nx < -0.65:
                    col = C("yellow", 3)
                elif nx < -0.30:
                    col = C("yellow", 5)
                elif nx < 0.05:
                    col = C("yellow", 4)
                elif nx < 0.42:
                    col = C("yellow", 3 if y < 16 else 2)
                elif nx < 0.72:
                    col = C("yellow", 1)
                else:
                    col = C("yellow", 2)

            pset(px, w, h, x, y, col)

    # Cast shadow under the overhanging leather cushion onto the brass bell crown
    seat_cx, seat_cy = cx, 5.5
    seat_rx, seat_ry = 8.6, 3.9
    for x in range(5, 23):
        nx = (x - seat_cx) / seat_rx
        if abs(nx) <= 1.0:
            y_skirt_bot = int(round(seat_cy + 2.6 + seat_ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for sy in (y_skirt_bot + 1, y_skirt_bot + 2):
                if 0 <= sy < h and px[x, sy][3] == 255:
                    pset(px, w, h, x, sy, C("yellow", 0 if sy == y_skirt_bot + 1 else 1))

    # 4. Round padded leather seat on the bell's crown (3/4 top plane + tacked front band)
    # Front padded leather band
    for x in range(5, 23):
        nx = (x - seat_cx) / seat_rx
        if abs(nx) <= 1.0:
            arc = seat_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top_front = int(round(seat_cy + arc))
            y_bot_front = int(round(seat_cy + 2.6 + arc))
            for y in range(y_top_front, y_bot_front + 1):
                if x in (5, 22) or y == y_bot_front or abs(nx) >= 0.90:
                    col = C("aka", 0)
                elif nx < -0.30:
                    col = C("aka", 4)
                elif nx < 0.25:
                    col = C("aka", 3)
                elif nx < 0.65:
                    col = C("aka", 2)
                else:
                    col = C("aka", 1)
                pset(px, w, h, x, y, col)

    # Leather seat round top plane
    for y in range(1, 11):
        for x in range(5, 23):
            nx = (x - seat_cx) / seat_rx
            ny = (y - seat_cy) / seat_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.83:
                    if ny > 0.25:
                        # Stitched leather piping separating top plane from front skirt
                        col = C("aka", 5 if nx < -0.1 else (4 if nx < 0.4 else 2))
                    else:
                        col = C("aka", 1 if (nx < 0.0 and ny < 0.0) else 0)
                else:
                    light = -0.55 * nx - 0.65 * ny
                    if light > 0.36:
                        col = C("aka", 6)
                    elif light > 0.08:
                        col = C("aka", 5)
                    elif light > -0.22:
                        col = C("aka", 4)
                    else:
                        col = C("aka", 3)
                pset(px, w, h, x, y, col)

    # Specular leather sheen & central tufted button dimple on cushion top
    for sx, sy in [(10, 3), (11, 3), (9, 4), (10, 4)]:
        pset(px, w, h, sx, sy, C("aka", 7))
    pset(px, w, h, 13, 5, C("aka", 1))
    pset(px, w, h, 14, 5, C("aka", 6))
    pset(px, w, h, 12, 4, C("aka", 3))
    pset(px, w, h, 15, 6, C("aka", 2))
    pset(px, w, h, 12, 6, C("aka", 3))
    pset(px, w, h, 15, 4, C("aka", 3))

    # Brass upholstery tacks along the front leather cushion skirt
    for tx, ty, shade in [(7, 9, 4), (10, 10, 5), (13, 11, 4), (16, 11, 4), (19, 10, 3), (21, 9, 2)]:
        pset(px, w, h, tx, ty, C("yellow", shade))

    # 5. Short wooden striker (mallet) docked at the right side in an iron bracket ring
    # Small shadow cast onto right edge of bell
    for sy in range(13, 20):
        pset(px, w, h, 22, sy, C("yellow", 0))

    # Turned wooden striker mallet head (x=24..29, y=10..14)
    mallet_head = [
        (10, 25, [C("cedar", 1), C("cedar", 5), C("cedar", 4), C("cedar", 0)]),
        (11, 24, [C("cedar", 1), C("cedar", 6), C("cedar", 5), C("cedar", 4), C("cedar", 2), C("cedar", 0)]),
        (12, 24, [C("cedar", 1), C("cedar", 6), C("cedar", 6), C("cedar", 4), C("cedar", 3), C("cedar", 0)]),
        (13, 24, [C("cedar", 0), C("cedar", 4), C("cedar", 4), C("cedar", 3), C("cedar", 1), C("cedar", 0)]),
        (14, 25, [C("cedar", 0), C("cedar", 3), C("cedar", 2), C("cedar", 0)]),
    ]
    for ry, x_start, cols in mallet_head:
        for i, col in enumerate(cols):
            pset(px, w, h, x_start + i, ry, col)

    # Turned wooden striker shaft & flared pommel stop (y=15..22)
    for ry in range(15, 21):
        pset(px, w, h, 25, ry, C("cedar", 1))
        pset(px, w, h, 26, ry, C("cedar", 5))
        pset(px, w, h, 27, ry, C("cedar", 3))
        pset(px, w, h, 28, ry, C("cedar", 0))
    # Flared bottom pommel knob
    for i, col in enumerate([C("cedar", 1), C("cedar", 5), C("cedar", 4), C("cedar", 2), C("cedar", 0)]):
        pset(px, w, h, 24 + i, 21, col)
    for i, col in enumerate([C("cedar", 0), C("cedar", 2), C("cedar", 1), C("cedar", 0)]):
        pset(px, w, h, 25 + i, 22, col)

    # Side iron docking clasp bolted to bell & wrapping striker shaft (y=15..17)
    pset(px, w, h, 22, 15, C("steel", 1))
    pset(px, w, h, 23, 15, C("steel", 4))
    pset(px, w, h, 24, 15, C("steel", 2))
    pset(px, w, h, 29, 15, C("steel", 1))
    for i, col in enumerate([C("steel", 0), C("steel", 3), C("steel", 5), C("steel", 4), C("steel", 3), C("steel", 2), C("steel", 0)]):
        pset(px, w, h, 23 + i, 16, col)
    for i, col in enumerate([C("steel", 0), C("steel", 1), C("steel", 1), C("steel", 0), C("steel", 0)]):
        pset(px, w, h, 24 + i, 17, col)

    return img


def draw_stoneware_jug(px, w: int, h: int, x0: int, y0: int, handle_side: str) -> None:
    """Draws a 9x9 stout two-tone glazed stoneware ale jug with cork stopper and ear handle."""
    # Cork stopper (dy=0, cols 3..5)
    pset(px, w, h, x0 + 3, y0, C("cedar", 6))
    pset(px, w, h, x0 + 4, y0, C("cedar", 4))
    pset(px, w, h, x0 + 5, y0, C("cedar", 1))

    # Stoneware flared spout lip (dy=1, cols 2..6)
    spout = [C("stone", 1), C("cream", 6), C("cream", 4), C("cream", 2), C("stone", 0)]
    for i, col in enumerate(spout):
        pset(px, w, h, x0 + 2 + i, y0 + 1, col)

    # Dipped chestnut-amber glazed shoulder (dy=2..4) & buff stoneware belly (dy=5..8)
    body_rows = [
        # dy = 2: upper glazed neck/shoulder (cols 1..7)
        (1, [C("rooftile", 0), C("rooftile", 4), C("rooftile", 5), C("rooftile", 4), C("rooftile", 3), C("rooftile", 2), C("rooftile", 0)]),
        # dy = 3: broad glazed shoulder (cols 0..8)
        (0, [C("rooftile", 1), C("rooftile", 4), C("rooftile", 6), C("rooftile", 5), C("rooftile", 4), C("rooftile", 3), C("rooftile", 2), C("rooftile", 1), C("rooftile", 0)]),
        # dy = 4: wavy glaze drip onto cream stoneware (cols 0..8)
        (0, [C("stone", 1), C("rooftile", 3), C("cream", 5), C("rooftile", 4), C("rooftile", 3), C("cream", 4), C("rooftile", 2), C("cream", 2), C("stone", 0)]),
        # dy = 5: stout cream stoneware belly (cols 0..8)
        (0, [C("stone", 1), C("cream", 5), C("cream", 6), C("cream", 5), C("cream", 4), C("cream", 4), C("cream", 3), C("cream", 1), C("stone", 0)]),
        # dy = 6: lower stoneware belly (cols 0..8)
        (0, [C("stone", 1), C("cream", 4), C("cream", 5), C("cream", 5), C("cream", 4), C("cream", 3), C("cream", 2), C("cream", 1), C("stone", 0)]),
        # dy = 7: base nested into ice (cols 1..7)
        (1, [C("stone", 1), C("cream", 4), C("cream", 4), C("cream", 3), C("cream", 2), C("cream", 1), C("stone", 0)]),
        # dy = 8: submerged lower rim (cols 2..6)
        (2, [C("cream", 2), C("cream", 3), C("cream", 2), C("cream", 1), C("stone", 0)]),
    ]
    for idx, (dx_off, cols) in enumerate(body_rows):
        ry = y0 + 2 + idx
        for i, col in enumerate(cols):
            pset(px, w, h, x0 + dx_off + i, ry, col)

    # Curved stoneware ear handle on outer side
    if handle_side == "left":
        pset(px, w, h, x0 - 1, y0 + 2, C("stone", 1))
        pset(px, w, h, x0, y0 + 2, C("cream", 5))
        pset(px, w, h, x0 - 1, y0 + 3, C("cream", 5))
        pset(px, w, h, x0 - 1, y0 + 4, C("cream", 3))
        pset(px, w, h, x0, y0 + 5, C("stone", 1))
    else:
        pset(px, w, h, x0 + 8, y0 + 2, C("cream", 3))
        pset(px, w, h, x0 + 9, y0 + 2, C("stone", 0))
        pset(px, w, h, x0 + 9, y0 + 3, C("cream", 3))
        pset(px, w, h, x0 + 9, y0 + 4, C("cream", 1))
        pset(px, w, h, x0 + 8, y0 + 5, C("stone", 0))


def build_boot_of_ale_cooler() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    rng = random.Random(2026)

    # 1. Soft opaque contact shadow beneath wide ice tub
    for y in range(27, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 28.6) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                pset(px, w, h, x, y, C("ink", 0 if d2 < 0.84 else 1))

    # 2. Leather apron bib rising at the back (y=0..11) + neck strap loop
    # Neck loop strap (y=0..3, x=11..20) with transparent neck opening at y=2..3, x=13..18
    hline(px, w, h, 13, 18, 0, C("wood", 1))
    pset(px, w, h, 12, 1, C("wood", 1))
    hline(px, w, h, 13, 16, 1, C("wood", 5))
    hline(px, w, h, 17, 18, 1, C("wood", 4))
    pset(px, w, h, 19, 1, C("wood", 0))
    for sy in (2, 3):
        pset(px, w, h, 11, sy, C("wood", 1))
        pset(px, w, h, 12, sy, C("wood", 5 if sy == 2 else 4))
        pset(px, w, h, 19, sy, C("wood", 3))
        pset(px, w, h, 20, sy, C("wood", 0))
    pset(px, w, h, 13, 2, C("wood", 0))
    pset(px, w, h, 18, 2, C("wood", 0))

    # Rising apron bib trapezoid (y=4..11)
    for y in range(4, 12):
        flare = (y - 4) // 3
        xa = 9 - flare
        xb = 22 + flare
        for x in range(xa, xb + 1):
            if y == 4:
                col = C("wood", 1 if x < 18 else 0)
            elif x == xa:
                col = C("wood", 1)
            elif x == xb:
                col = C("wood", 0)
            elif y == 5 and xa + 1 <= x <= xb - 1:
                # Top stitched leather hem highlight
                col = C("wood", 5 if (x % 2 == 0 and x < 18) else (4 if x < 18 else 3))
            elif (x == xa + 1 or x == xb - 1) and y % 2 == 1:
                col = C("wood", 4 if x == xa + 1 else 3)
            else:
                if x < 14:
                    col = C("wood", 3)
                elif x < 19:
                    col = C("wood", 2)
                else:
                    col = C("wood", 1)
            pset(px, w, h, x, y, col)

    # Brass corner grommets where neck strap meets bib
    pset(px, w, h, 11, 4, C("yellow", 4))
    pset(px, w, h, 20, 4, C("yellow", 3))

    # 3. Wide wooden ice tub (top plane ellipse y=9..17, staves & bottom hoop y=13..29)
    tub_cx, tub_cy = 15.5, 13.2
    tub_rx, tub_ry = 13.5, 4.1

    # Wooden stave body + bottom riveted steel hoop (before apron wrap)
    for y in range(13, 30):
        t = (y - 13.0) / 16.0
        cur_rx = 13.5 - 2.0 * t
        for x in range(2, 30):
            nx = (x - tub_cx) / cur_rx
            if abs(nx) > 1.0:
                continue
            arc_bot = 26.2 + 2.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > int(round(arc_bot)):
                continue
            dist_bot = int(round(arc_bot)) - y
            is_border = (abs(x - tub_cx) >= cur_rx - 0.9)

            if dist_bot == 0:
                col = C("steel", 0)
            elif dist_bot == 1:
                # Bottom riveted iron hoop peeking beneath leather apron
                if is_border:
                    col = C("steel", 0)
                elif x in (7, 13, 19, 24):
                    col = C("steel", 5 if nx < 0.0 else 3)
                elif nx < -0.35:
                    col = C("steel", 4)
                elif nx < 0.30:
                    col = C("steel", 3)
                else:
                    col = C("steel", 1)
            else:
                # Blonde cedar/oak vertical tub staves
                if is_border:
                    col = C("cedar", 0)
                elif x in (6, 10, 15, 20, 25):
                    col = C("cedar", 2 if nx < 0.0 else 1)
                elif nx < -0.45:
                    col = C("cedar", 6)
                elif nx < 0.0:
                    col = C("cedar", 5)
                elif nx < 0.45:
                    col = C("cedar", 4)
                else:
                    col = C("cedar", 2)
            pset(px, w, h, x, y, col)

    # Forged iron side carry handles on wide tub (x=0..1 and x=30..31, y=13..16)
    for dy, lcols, rcols in [
        (13, [C("steel", 2), C("steel", 4)], [C("steel", 3), C("steel", 1)]),
        (14, [C("steel", 4), C("ink", 0)], [C("ink", 0), C("steel", 2)]),
        (15, [C("steel", 3), C("steel", 2)], [C("steel", 1), C("steel", 1)]),
        (16, [C("steel", 0), C("steel", 0)], [C("steel", 0), C("steel", 0)]),
    ]:
        pset(px, w, h, 0, dy, lcols[0])
        pset(px, w, h, 1, dy, lcols[1])
        pset(px, w, h, 30, dy, rcols[0])
        pset(px, w, h, 31, dy, rcols[1])

    # Tub top wooden rim (back & sides) + sparkling crushed ice basin
    for y in range(9, 18):
        for x in range(2, 30):
            nx = (x - tub_cx) / tub_rx
            ny = (y - tub_cy) / tub_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                in_ice = ((x - tub_cx) / 11.4) ** 2 + ((y - 13.4) / 3.1) ** 2 <= 1.0
                if not in_ice:
                    if d2 >= 0.85:
                        # Preserve continuous dark leather bib behind the tub's back center
                        if ny < -0.35 and 7 <= x <= 24:
                            col = C("wood", 0)
                        else:
                            col = C("cedar", 1 if (nx < 0.2 and ny < 0.0) else 0)
                    elif nx < -0.25:
                        col = C("cedar", 6)
                    elif nx < 0.35:
                        col = C("cedar", 5)
                    else:
                        col = C("cedar", 3)
                    pset(px, w, h, x, y, col)
                else:
                    # Crushed ice bed
                    r = rng.random()
                    if r < 0.22:
                        col = C("glass", 2)
                    elif r < 0.50:
                        col = C("glass", 4)
                    elif r < 0.80:
                        col = C("glass", 5)
                    else:
                        col = C("glass", 6)
                    pset(px, w, h, x, y, col)

    # Crisp faceted ice chunks around back & middle
    for ix, iy in [(5, 13), (6, 12), (15, 12), (16, 13), (25, 13), (15, 14)]:
        pset(px, w, h, ix, iy, C("white", 6))
        pset(px, w, h, ix + 1, iy, C("glass", 5))

    # 4. Pair of stoneware ale jugs nestled into the ice in front of the rising bib
    draw_stoneware_jug(px, w, h, 6, 7, "left")
    draw_stoneware_jug(px, w, h, 17, 7, "right")

    # Foreground ice cubes piled up over the lower bases of both stoneware jugs
    ice_clusters = [
        (5, 14, C("glass", 6)), (6, 14, C("white", 6)), (7, 15, C("glass", 6)),
        (8, 15, C("white", 6)), (9, 15, C("glass", 5)), (10, 15, C("glass", 3)),
        (11, 15, C("white", 6)), (12, 15, C("glass", 5)), (13, 14, C("glass", 6)),
        (14, 15, C("white", 6)), (15, 15, C("glass", 5)), (16, 15, C("glass", 3)),
        (17, 15, C("glass", 6)), (18, 15, C("white", 6)), (19, 15, C("glass", 5)),
        (20, 15, C("glass", 4)), (21, 15, C("white", 6)), (22, 15, C("glass", 5)),
        (23, 15, C("glass", 3)), (24, 14, C("white", 6)), (25, 14, C("glass", 5)),
    ]
    for ix, iy, col in ice_clusters:
        pset(px, w, h, ix, iy, col)

    # Redraw front wooden tub lip cleanly enclosing the foreground ice
    for x in range(3, 29):
        nx = (x - tub_cx) / tub_rx
        if abs(nx) <= 0.96:
            y_rim = int(round(tub_cy + tub_ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            pset(px, w, h, x, y_rim - 1, C("cedar", 6 if nx < -0.15 else (5 if nx < 0.35 else 3)))
            pset(px, w, h, x, y_rim, C("cedar", 4 if nx < 0.0 else (3 if nx < 0.4 else 1)))

    # 5. Leather apron skirt wrapping the wide ice tub front + ties knotted across front
    for x in range(3, 29):
        nx = (x - tub_cx) / 12.8
        if abs(nx) > 1.0:
            continue
        curve = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_apron_top = int(round(14.6 + 3.2 * curve))
        y_apron_bot = int(round(23.5 + 2.7 * curve))

        for y in range(y_apron_top, y_apron_bot + 1):
            is_side = (x == 3 or x == 28 or abs(nx) > 0.94)
            if y == y_apron_top or y == y_apron_bot or is_side:
                col = C("wood", 0 if (nx > 0.2 or y == y_apron_bot) else 1)
            elif y == y_apron_bot - 1 and (x % 2 == 0):
                # Stitched leather bottom hem
                col = C("wood", 5 if nx < 0.0 else 3)
            else:
                # Curved leather apron shading with subtle drape creases
                if x in (9, 22) and y >= y_apron_top + 2:
                    col = C("wood", 2 if x == 9 else 1)
                elif nx < -0.42:
                    col = C("wood", 4)
                elif nx < 0.05:
                    col = C("wood", 3)
                elif nx < 0.50:
                    col = C("wood", 2)
                else:
                    col = C("wood", 1)
            pset(px, w, h, x, y, col)

    # Contrasting tan leather apron ties wrapping horizontally across front
    for x in range(3, 29):
        if 14 <= x <= 17:
            continue
        nx = (x - tub_cx) / 12.8
        if abs(nx) > 1.0:
            continue
        curve = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_tie = int(round(17.5 + 3.1 * curve))
        top_shade = 6 if nx < -0.25 else (5 if nx < 0.25 else 3)
        bot_shade = 4 if nx < -0.25 else (3 if nx < 0.25 else 2)
        if x in (3, 28):
            pset(px, w, h, x, y_tie, C("cedar", 1))
            pset(px, w, h, x, y_tie + 1, C("cedar", 0))
        else:
            pset(px, w, h, x, y_tie, C("cedar", top_shade))
            pset(px, w, h, x, y_tie + 1, C("cedar", bot_shade))
            pset(px, w, h, x, y_tie + 2, C("wood", 0))

    # Central leather knot tied across the front (x=14..17, y=20..23)
    knot = [
        (20, [C("cedar", 2), C("cream", 5), C("cedar", 6), C("cedar", 1)]),
        (21, [C("cedar", 6), C("cedar", 5), C("cedar", 3), C("cedar", 5)]),
        (22, [C("cedar", 4), C("cedar", 1), C("cedar", 5), C("cedar", 3)]),
        (23, [C("cedar", 1), C("wood", 0), C("wood", 0), C("cedar", 1)]),
    ]
    for ky, kcols in knot:
        for i, col in enumerate(kcols):
            pset(px, w, h, 14 + i, ky, col)

    # Two hanging knotted tie ends draping down the front of the apron
    # Left hanging tie tail
    left_tail = [
        (13, 23, C("cedar", 5)), (14, 23, C("cedar", 3)),
        (13, 24, C("cedar", 6)), (14, 24, C("cedar", 3)), (15, 24, C("wood", 0)),
        (12, 25, C("cedar", 5)), (13, 25, C("cedar", 4)), (14, 25, C("wood", 0)),
        (12, 26, C("cedar", 4)), (13, 26, C("cedar", 2)), (14, 26, C("wood", 0)),
        (12, 27, C("cedar", 1)), (13, 27, C("steel", 0)),
    ]
    # Right hanging tie tail (slightly longer for natural asymmetry)
    right_tail = [
        (17, 23, C("cedar", 4)), (18, 23, C("cedar", 2)),
        (17, 24, C("cedar", 5)), (18, 24, C("cedar", 3)), (19, 24, C("wood", 0)),
        (18, 25, C("cedar", 5)), (19, 25, C("cedar", 2)), (20, 25, C("wood", 0)),
        (18, 26, C("cedar", 4)), (19, 26, C("cedar", 2)), (20, 26, C("wood", 0)),
        (18, 27, C("cedar", 3)), (19, 27, C("cedar", 1)), (20, 27, C("steel", 0)),
        (19, 28, C("cedar", 0)),
    ]
    for tx, ty, col in left_tail + right_tail:
        pset(px, w, h, tx, ty, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(1337)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cider-apple-dumpling-pan", (32, 16), build_cider_apple_dumpling_pan()),
        ("fa-innkeepers-bell-stool", (32, 32), build_innkeepers_bell_stool()),
        ("fa-boot-of-ale-cooler", (32, 32), build_boot_of_ale_cooler()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()