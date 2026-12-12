import math
import os
import sys
from PIL import Image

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


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMP_RGBA.values() for c in cols
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def pset(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hspan(px, w: int, h: int, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        pset(px, w, h, x, y, col)


def vspan(px, w: int, h: int, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        pset(px, w, h, x, y, col)


def bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def outline_points(px, w: int, h: int, pts: list[tuple[int, int]], out_col: tuple[int, int, int, int]) -> None:
    for x, y in pts:
        pset(px, w, h, x, y, out_col)
        pset(px, w, h, x - 1, y, out_col)
        pset(px, w, h, x + 1, y, out_col)
        pset(px, w, h, x, y - 1, out_col)
        pset(px, w, h, x, y + 1, out_col)


def draw_maple_seed_iron_board() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the folding X-legs and board center
    hspan(px, w, h, 9, 16, 28, c("pavement", 1))
    hspan(px, w, h, 8, 17, 29, c("pavement", 1))
    hspan(px, w, h, 10, 15, 30, c("pavement", 1))
    hspan(px, w, h, 10, 15, 28, c("asphalt", 0))
    hspan(px, w, h, 10, 15, 29, c("asphalt", 0))

    hspan(px, w, h, 30, 37, 28, c("pavement", 1))
    hspan(px, w, h, 29, 38, 29, c("pavement", 1))
    hspan(px, w, h, 31, 36, 30, c("pavement", 1))
    hspan(px, w, h, 31, 36, 28, c("asphalt", 0))
    hspan(px, w, h, 31, 36, 29, c("asphalt", 0))

    hspan(px, w, h, 18, 28, 29, c("pavement", 1))

    # 2. Recessed back pair of folding twig X-legs
    back_leg_a = bresenham(13, 15, 35, 26)
    back_leg_b = bresenham(35, 15, 13, 26)
    back_pts = back_leg_a + back_leg_b
    outline_points(px, w, h, back_pts, c("darkwood", 0))
    for x, y in back_pts:
        col = c("darkwood", 3) if (x + y < 44 and y > 17) else c("darkwood", 2)
        pset(px, w, h, x, y, col)

    # 3. 3/4 depth foot crossbars connecting back feet to front feet
    left_foot = bresenham(13, 26, 10, 28)
    right_foot = bresenham(35, 26, 32, 28)
    outline_points(px, w, h, left_foot + right_foot, c("wood", 0))
    for x, y in left_foot:
        pset(px, w, h, x, y, c("wood", 4) if x <= 11 else c("wood", 3))
    for x, y in right_foot:
        pset(px, w, h, x, y, c("wood", 3) if x <= 33 else c("wood", 2))

    # 4. Foreground pair of folding twig X-legs (Leg 1 under, Leg 2 crossing over)
    front_leg_1 = bresenham(33, 16, 11, 28)
    outline_points(px, w, h, front_leg_1, c("wood", 0))
    for x, y in front_leg_1:
        if y <= 17:
            col = c("wood", 2)
        elif x < 20:
            col = c("wood", 5)
        elif x < 27:
            col = c("wood", 4)
        else:
            col = c("wood", 3)
        pset(px, w, h, x, y, col)

    # Small twig bark stub on front_leg_1
    pset(px, w, h, 14, 25, c("wood", 0))
    pset(px, w, h, 15, 24, c("wood", 0))
    pset(px, w, h, 15, 25, c("wood", 4))

    front_leg_2 = bresenham(11, 16, 33, 28)
    outline_points(px, w, h, front_leg_2, c("wood", 0))
    for x, y in front_leg_2:
        if y <= 17:
            col = c("wood", 3)
        elif x < 24:
            col = c("wood", 5)
        elif x < 30:
            col = c("wood", 4)
        else:
            col = c("wood", 3)
        pset(px, w, h, x, y, col)

    # Small twig bark stub on front_leg_2
    pset(px, w, h, 16, 17, c("wood", 0))
    pset(px, w, h, 17, 18, c("wood", 0))
    pset(px, w, h, 16, 18, c("wood", 5))

    # Scissor pivot pin at the center X crossing
    pset(px, w, h, 22, 22, c("steel", 6))
    pset(px, w, h, 23, 22, c("steel", 3))

    # 5. Maple-seed ironing board flat top + projecting round seed bulge
    # Map x -> (y_top, y_bot) for the top plane
    wing_profile: dict[int, tuple[int, int]] = {
        2: (11, 12),
        3: (10, 13),
        4: (9, 13),
        5: (9, 14),
        6: (8, 14),
        7: (8, 14),
        8: (8, 15),
        9: (7, 15),
        10: (7, 15),
        11: (7, 15),
        12: (7, 15),
        13: (7, 15),
        14: (7, 16),
        15: (7, 16),
        16: (7, 16),
        17: (7, 16),
        18: (7, 16),
        19: (7, 16),
        20: (7, 16),
        21: (7, 16),
        22: (7, 16),
        23: (7, 16),
        24: (7, 16),
        25: (7, 16),
        26: (7, 16),
        27: (7, 16),
        28: (7, 15),
        29: (7, 15),
        30: (7, 15),
        31: (7, 15),
        32: (8, 15),
        33: (8, 15),
        34: (8, 14),
        35: (8, 14),
    }

    seed_profile: dict[int, tuple[int, int]] = {
        36: (7, 15),
        37: (6, 15),
        38: (6, 15),
        39: (6, 15),
        40: (6, 15),
        41: (6, 15),
        42: (6, 15),
        43: (7, 14),
        44: (8, 13),
    }

    # Draw golden maple-wing ironing surface & front thickness (x = 2..35)
    vspan(px, w, h, 2, 11, 13, c("cha", 0))
    for x in range(3, 36):
        yt, yb = wing_profile[x]
        # Top outline
        pset(px, w, h, x, yt, c("cha", 0))
        # Front vertical thickness & bottom outline
        front_col = c("cha", 3) if x <= 21 else c("cha", 2)
        pset(px, w, h, x, yb + 1, front_col)
        pset(px, w, h, x, yb + 2, c("cha", 0))

        # Top plane interior
        for y in range(yt + 1, yb + 1):
            if y == yb:
                # Crisp front bevel separating top plane from front edge
                pset(px, w, h, x, y, c("cha", 4))
            elif y == yt + 1 and x >= 4:
                # Raised straight-ish maple samara dorsal rib along back edge
                if 7 <= x <= 19:
                    rib_col = c("rooftile", 6)
                elif x <= 28:
                    rib_col = c("cha", 7)
                else:
                    rib_col = c("cha", 6)
                pset(px, w, h, x, y, rib_col)
            elif y == yt + 2 and 8 <= x <= 34:
                # Subtle lower slope of the dorsal rib
                pset(px, w, h, x, y, c("cha", 5))
            else:
                # Smooth flat golden-maple ironing surface (no grid/bumps)
                if x <= 14 and y <= 12:
                    surf_col = c("cedar", 6)
                elif x >= 29:
                    surf_col = c("cha", 6)
                else:
                    surf_col = c("cedar", 5)
                pset(px, w, h, x, y, surf_col)

    # Two smooth continuous sweeping maple-wing veins
    vein_1 = [
        (34, 11), (33, 11), (32, 11), (31, 11), (30, 12), (29, 12),
        (28, 12), (27, 12), (26, 12), (25, 12), (24, 13), (23, 13),
        (22, 13), (21, 13), (20, 13), (19, 13), (18, 13), (17, 13),
        (16, 13), (15, 13), (14, 13), (13, 13), (12, 13), (11, 13),
        (10, 13), (9, 13),
    ]
    vein_2 = [
        (21, 10), (20, 10), (19, 11), (18, 11), (17, 11), (16, 11),
        (15, 11), (14, 11), (13, 11), (12, 11), (11, 11), (10, 11),
        (9, 11), (8, 11), (7, 11),
    ]
    for vx, vy in vein_1 + vein_2:
        pset(px, w, h, vx, vy, c("cedar", 4))

    # Draw plump projecting round seed bulge at the broad end (x = 36..44)
    hx, hy = 39.0, 8.5
    for x in range(36, 45):
        yt, yb = seed_profile[x]
        pset(px, w, h, x, yt, c("floorwood", 0))
        if x == 44:
            vspan(px, w, h, 44, yt, yb + 1, c("floorwood", 0))
            pset(px, w, h, 44, 9, c("floorwood", 3))
            pset(px, w, h, 44, 10, c("floorwood", 2))
            continue

        # Plump 3px front depth on the round seed pod
        if 37 <= x <= 42:
            pset(px, w, h, x, yb + 1, c("floorwood", 2))
            pset(px, w, h, x, yb + 2, c("floorwood", 1))
            pset(px, w, h, x, yb + 3, c("floorwood", 0))
        else:
            pset(px, w, h, x, yb + 1, c("floorwood", 2))
            pset(px, w, h, x, yb + 2, c("floorwood", 0))

        for y in range(yt + 1, yb + 1):
            if x == 36:
                # Seed-pocket crease separating flat wing from round seed nut
                col = c("floorwood", 2) if 9 <= y <= 14 else c("floorwood", 3)
            else:
                dist = math.hypot(x - hx, (y - hy) * 1.05)
                if dist <= 1.5:
                    col = c("rooftile", 6)
                elif dist <= 2.8:
                    col = c("floorwood", 5)
                elif dist <= 4.3:
                    col = c("floorwood", 4)
                elif dist <= 5.6:
                    col = c("floorwood", 3)
                else:
                    col = c("floorwood", 2)
            pset(px, w, h, x, y, col)

    # Organic seed-pod dimple & tiny projecting curved stem tip
    pset(px, w, h, 39, 11, c("floorwood", 2))
    pset(px, w, h, 40, 12, c("floorwood", 2))
    pset(px, w, h, 41, 12, c("floorwood", 2))
    pset(px, w, h, 39, 10, c("floorwood", 5))

    pset(px, w, h, 45, 8, c("floorwood", 0))
    pset(px, w, h, 45, 9, c("floorwood", 4))
    pset(px, w, h, 45, 10, c("floorwood", 0))
    pset(px, w, h, 46, 8, c("floorwood", 0))
    pset(px, w, h, 46, 9, c("floorwood", 0))

    # 6. Small black cast-iron flat iron resting on the board (x = 20..30, y = 2..12)
    # Subtle contact shadow cast by the iron onto the golden board surface
    hspan(px, w, h, 21, 30, 13, c("cha", 3))
    vspan(px, w, h, 31, 9, 12, c("cha", 3))

    # Pointed left-facing iron base & heavy wedge body
    vspan(px, w, h, 20, 10, 11, c("kuro", 0))

    pset(px, w, h, 21, 9, c("kuro", 0))
    pset(px, w, h, 21, 10, c("kuro", 4))
    pset(px, w, h, 21, 11, c("kuro", 1))
    pset(px, w, h, 21, 12, c("kuro", 0))

    pset(px, w, h, 22, 8, c("kuro", 0))
    pset(px, w, h, 22, 9, c("kuro", 5))
    pset(px, w, h, 22, 10, c("kuro", 3))
    pset(px, w, h, 22, 11, c("kuro", 1))
    pset(px, w, h, 22, 12, c("kuro", 0))

    for x in range(23, 30):
        pset(px, w, h, x, 7, c("kuro", 0))
        pset(px, w, h, x, 8, c("kuro", 5) if x <= 26 else c("kuro", 4))
        pset(px, w, h, x, 9, c("kuro", 3))
        pset(px, w, h, x, 10, c("kuro", 2))
        pset(px, w, h, x, 11, c("kuro", 1))
        pset(px, w, h, x, 12, c("kuro", 0))

    vspan(px, w, h, 30, 8, 12, c("kuro", 0))

    # Hollow D-shaped handle arch on top of the flat iron (leaves x=25..27, y=5..6 open)
    vspan(px, w, h, 23, 4, 7, c("kuro", 0))
    vspan(px, w, h, 24, 4, 6, c("kuro", 4))
    vspan(px, w, h, 24, 7, 8, c("kuro", 2))

    vspan(px, w, h, 28, 4, 6, c("kuro", 2))
    vspan(px, w, h, 28, 7, 8, c("kuro", 1))
    vspan(px, w, h, 29, 4, 7, c("kuro", 0))

    hspan(px, w, h, 24, 28, 2, c("kuro", 0))
    for x in range(24, 29):
        pset(px, w, h, x, 3, c("kuro", 5) if x <= 26 else c("kuro", 3))
    hspan(px, w, h, 25, 27, 4, c("kuro", 0))

    return img


def draw_button_wheel(
    px, w: int, h: int, cx: int, cy: int, shaded: bool = False
) -> None:
    # 9x9 pixel circle (radius 4) with raised ivory rim, concave dish, and 4 buttonholes
    half_widths = {0: 4, 1: 4, 2: 4, 3: 3, 4: 2}
    for dy in range(-4, 5):
        hw = half_widths[abs(dy)]
        for dx in range(-hw, hw + 1):
            x, y = cx + dx, cy + dy
            is_edge = (abs(dx) == hw) or (abs(dy) == 4) or (
                abs(dy) == 3 and abs(dx) == 3
            )
            if is_edge:
                col = c("cream", 0)
            elif abs(dx) <= 2 and abs(dy) <= 2 and not (abs(dx) == 2 and abs(dy) == 2):
                # Recessed inner button dish
                if dx + dy >= 1:
                    col = c("cream", 3 if shaded else 4)
                elif dx + dy <= -1:
                    col = c("cream", 1 if shaded else 2)
                else:
                    col = c("cream", 2 if shaded else 3)
            else:
                # Raised outer button rim
                if dx + dy <= -2:
                    col = c("cream", 4 if shaded else 6)
                elif dx + dy <= 0:
                    col = c("cream", 3 if shaded else 5)
                else:
                    col = c("cream", 2 if shaded else 3)
            pset(px, w, h, x, y, col)

    # Four distinct buttonholes in a 2x2 grid + red thread center stitch
    for hx_off, hy_off in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        pset(px, w, h, cx + hx_off, cy + hy_off, c("ink", 0))
    pset(px, w, h, cx, cy, c("red", 2 if shaded else 3))


def draw_cotton_reel_road_roller() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadows (opaque dark ramp pixels)
    hspan(px, w, h, 14, 23, 26, c("pavement", 1))
    hspan(px, w, h, 12, 25, 27, c("pavement", 1))
    hspan(px, w, h, 12, 25, 28, c("pavement", 1))
    hspan(px, w, h, 14, 23, 29, c("pavement", 1))
    hspan(px, w, h, 14, 23, 27, c("asphalt", 0))
    hspan(px, w, h, 14, 23, 28, c("asphalt", 0))

    hspan(px, w, h, 26, 33, 26, c("pavement", 1))
    hspan(px, w, h, 38, 46, 23, c("pavement", 1))
    hspan(px, w, h, 39, 45, 24, c("pavement", 1))
    hspan(px, w, h, 40, 45, 23, c("asphalt", 0))

    hspan(px, w, h, 31, 39, 28, c("pavement", 1))
    hspan(px, w, h, 32, 38, 29, c("pavement", 1))
    hspan(px, w, h, 33, 37, 28, c("asphalt", 0))

    # 2. Far rear button wheel peeking out behind the back-right of the squat cart
    draw_button_wheel(px, w, h, 42, 19, shaded=True)

    # 3. Sturdy wooden chassis beams linking the front thread-spool frame to the cart body
    hspan(px, w, h, 24, 28, 11, c("darkwood", 0))
    hspan(px, w, h, 24, 28, 12, c("darkwood", 4))
    hspan(px, w, h, 24, 28, 13, c("darkwood", 0))

    hspan(px, w, h, 24, 28, 20, c("darkwood", 0))
    hspan(px, w, h, 24, 28, 21, c("darkwood", 3))
    hspan(px, w, h, 24, 28, 22, c("darkwood", 0))

    # 4. Squat wooden cart body (x = 27..42, y = 10..21) in 3/4 top-down perspective
    # Outer dark cedar box outline
    hspan(px, w, h, 28, 41, 10, c("cedar", 0))
    hspan(px, w, h, 28, 41, 21, c("cedar", 0))
    vspan(px, w, h, 27, 11, 20, c("cedar", 0))
    vspan(px, w, h, 42, 11, 20, c("cedar", 0))

    # Top plane rim (y = 11..14) + recessed hollow interior cart tray (x = 29..40, y = 12..13)
    for x in range(28, 42):
        pset(px, w, h, x, 11, c("cedar", 6) if x <= 36 else c("cedar", 5))
        pset(px, w, h, x, 14, c("cedar", 5) if x <= 37 else c("cedar", 4))
    vspan(px, w, h, 28, 11, 14, c("cedar", 6))
    vspan(px, w, h, 41, 11, 14, c("cedar", 4))

    for x in range(29, 41):
        pset(px, w, h, x, 12, c("wood", 1))
        pset(px, w, h, x, 13, c("wood", 2) if x in (32, 36) else c("wood", 3))

    # Front planked side face (y = 15..20)
    vspan(px, w, h, 28, 15, 20, c("cedar", 5))
    vspan(px, w, h, 41, 15, 20, c("cedar", 2))
    for x in range(29, 41):
        pset(px, w, h, x, 15, c("cedar", 4) if x <= 35 else c("cedar", 3))
        pset(px, w, h, x, 16, c("cedar", 4) if x <= 34 else c("cedar", 3))
        pset(px, w, h, x, 17, c("cedar", 1))  # Horizontal plank seam
        pset(px, w, h, x, 18, c("cedar", 3) if x <= 34 else c("cedar", 2))
        pset(px, w, h, x, 19, c("cedar", 3) if x <= 33 else c("cedar", 2))
        pset(px, w, h, x, 20, c("cedar", 1))

    # Tiny corner iron rivets on cart box
    pset(px, w, h, 28, 16, c("steel", 3))
    pset(px, w, h, 28, 19, c("steel", 3))
    pset(px, w, h, 41, 16, c("steel", 1))
    pset(px, w, h, 41, 19, c("steel", 1))

    # 5. Near rear button wheel mounted in front of the cart's rear lower corner
    draw_button_wheel(px, w, h, 35, 24, shaded=False)

    # 6. Far prong of the red forked handle wrapping over/behind the spool's back flange
    back_fork = [
        (9, 14), (9, 13), (9, 12), (10, 11), (10, 10), (10, 9),
        (11, 8), (11, 7), (12, 6), (13, 5), (14, 5), (15, 5),
        (16, 5), (17, 5), (18, 5),
    ]
    outline_points(px, w, h, back_fork, c("red", 0))
    for x, y in back_fork:
        pset(px, w, h, x, y, c("red", 4) if y <= 7 else c("red", 3))

    # 7. Big wooden thread spool front roller (x = 12..25, y = 5..27)
    # 7A. Back wooden spool flange (14px wide: x = 12..25, protruding 2px wider than thread core)
    back_flange_spans = {
        5: (15, 22),
        6: (13, 24),
        7: (12, 25),
        8: (12, 25),
        9: (12, 25),
        10: (12, 25),
        11: (13, 24),
    }
    for y, (x0, x1) in back_flange_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y == 5
                or y == 11
                or x == x0
                or x == x1
                or (y == 6 and (x == 13 or x == 24))
            )
            if is_border:
                col = c("floorwood", 0)
            elif y <= 7 and x <= 20:
                col = c("floorwood", 5)
            elif x <= 18:
                col = c("floorwood", 4)
            elif x <= 22:
                col = c("floorwood", 3)
            else:
                col = c("floorwood", 2)
            pset(px, w, h, x, y, col)

    # 7B. Thick white cotton thread cylinder wound around the spool core (10px wide: x = 14..23)
    cotton_spans = {
        7: (16, 21),
        8: (15, 22),
        9: (14, 23),
        10: (14, 23),
        11: (14, 23),
        12: (14, 23),
        13: (14, 23),
        14: (14, 23),
        15: (14, 23),
        16: (14, 23),
        17: (14, 23),
    }
    base_cotton_idx = {
        14: 0,
        15: 4,
        16: 6,
        17: 6,
        18: 5,
        19: 5,
        20: 4,
        21: 3,
        22: 2,
        23: 0,
    }
    for y, (x0, x1) in cotton_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                pset(px, w, h, x, y, c("white", 0))
                continue
            idx = base_cotton_idx[x]
            # Arched horizontal thread-winding striations every 2 rows
            arch_y = y - (1 if x in (15, 16, 21, 22) else 0)
            if arch_y in (9, 11, 13, 15):
                idx = max(1, idx - 2 if idx >= 5 else idx - 1)
            pset(px, w, h, x, y, c("white", idx))

    # 7C. Front wooden spool flange (14px wide: x = 12..25, y = 16..27) with center axle hole
    front_flange_spans = {
        16: (15, 22),
        17: (13, 24),
        18: (12, 25),
        19: (12, 25),
        20: (12, 25),
        21: (12, 25),
        22: (12, 25),
        23: (12, 25),
        24: (12, 25),
        25: (13, 24),
        26: (14, 23),
        27: (16, 21),
    }
    fcx, fcy = 18.5, 21.5
    for y, (x0, x1) in front_flange_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y in (16, 27)
                or x in (x0, x1)
                or (y == 17 and x in (13, 14, 23, 24))
                or (y == 26 and x in (14, 15, 22, 23))
            )
            if is_border:
                col = c("floorwood", 0)
            elif y == 17 and 15 <= x <= 21:
                # Sunlit top bevel separating front wooden flange from white cotton behind
                col = c("floorwood", 5)
            elif y >= 25 or x == 24:
                # Chunky lower-right wooden disk thickness
                col = c("floorwood", 1)
            else:
                dist = math.hypot((x - fcx) * 0.9, (y - fcy) * 1.05)
                if dist <= 1.3:
                    col = c("wood", 0)  # Center spool bore hole
                elif 2.3 <= dist <= 3.2:
                    # Turned concentric spool ring groove
                    col = c("floorwood", 3 if (x + y <= 40) else 2)
                else:
                    if (x - fcx) + (y - fcy) <= -1.5:
                        col = c("floorwood", 5)
                    elif (x - fcx) + (y - fcy) <= 2.0:
                        col = c("floorwood", 4)
                    else:
                        col = c("floorwood", 3)
            pset(px, w, h, x, y, col)

    # Tiny loose white cotton thread tail curling onto the upper-right of the front flange
    pset(px, w, h, 21, 16, c("white", 5))
    pset(px, w, h, 22, 17, c("white", 4))

    # 8. Long red pull handle, T-grip, and front fork prong pinning into the spool axle
    front_fork = [
        (9, 14), (10, 15), (10, 16), (11, 17), (11, 18),
        (12, 19), (13, 20), (14, 21), (15, 21), (16, 21),
        (17, 21), (18, 21),
    ]
    pull_shaft_top = [
        (9, 13), (8, 13), (7, 12), (6, 12), (5, 11), (4, 11), (3, 10),
    ]
    pull_shaft_bot = [
        (9, 14), (8, 14), (7, 13), (6, 13), (5, 12), (4, 12), (3, 11),
    ]
    t_grip = [
        (4, 9), (3, 9), (3, 10), (2, 11), (2, 12), (1, 12),
    ]

    all_handle_pts = front_fork + pull_shaft_top + pull_shaft_bot + t_grip
    outline_points(px, w, h, all_handle_pts, c("red", 0))

    for x, y in front_fork:
        pset(px, w, h, x, y, c("red", 4) if x <= 14 else c("red", 3))
    for x, y in pull_shaft_bot:
        pset(px, w, h, x, y, c("red", 3))
    for x, y in pull_shaft_top:
        pset(px, w, h, x, y, c("red", 5) if x <= 6 else c("red", 4))

    # T-bar pull grip shading
    pset(px, w, h, 3, 9, c("red", 5))
    pset(px, w, h, 4, 9, c("red", 4))
    pset(px, w, h, 3, 10, c("red", 5))
    pset(px, w, h, 2, 11, c("red", 4))
    pset(px, w, h, 2, 12, c("red", 3))
    pset(px, w, h, 1, 12, c("red", 4))

    # Steel axle pin securing the red fork into the wooden spool center
    pset(px, w, h, 19, 21, c("steel", 6))
    pset(px, w, h, 19, 22, c("steel", 3))

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-maple-seed-iron-board": (draw_maple_seed_iron_board(), (48, 32)),
        "fa-cotton-reel-road-roller": (draw_cotton_reel_road_roller(), (48, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, sprite_id, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()