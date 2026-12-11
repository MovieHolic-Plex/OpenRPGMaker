import math
import os
import pathlib
import random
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


C = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in C.values() for (r, g, b, _) in cols}


def pset(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def ellipse_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def draw_potato_roaster() -> Image.Image:
    """Draw 32x32 low round red clay oven in 3/4 view with open coal top, 3 golden potatoes, and closed small side door."""
    random.seed(101)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    brick = C["brick"]
    aka = C["aka"]
    kuro = C["kuro"]
    steel = C["steel"]
    wood = C["wood"]
    yellow = C["yellow"]
    orange = C["orange"]
    red = C["red"]
    cream = C["cream"]
    ink = C["ink"]
    pave = C["pavement"]

    cx = 15.5

    # 1. Soft opaque contact shadow underneath the clay base
    for y in range(21, 31):
        for x in range(3, 30):
            d = ellipse_dist(x, y, cx + 0.7, 24.0, 12.2, 5.7)
            if d <= 1.0:
                pset(img, x, y, ink[0] if d < 0.76 else pave[0])

    # 2. Construct squat barrel-shaped clay oven silhouette from stacked horizontal ellipses
    body_mask: set[tuple[int, int]] = set()
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        cy_t = 9.0 + 13.5 * t
        rx_t = 12.5 + 1.0 * math.sin(math.pi * t) - 1.0 * t
        ry_t = 5.8 - 0.3 * t
        for y in range(2, 30):
            for x in range(1, 31):
                if ellipse_dist(x, y, cx, cy_t, rx_t, ry_t) <= 1.0:
                    body_mask.add((x, y))

    # Molded clay band y-coordinate curve across the front wall
    def band_y(x_pos: int) -> int:
        nx = max(-1.0, min(1.0, (x_pos - cx) / 13.0))
        return round(14.8 + 5.5 * math.sqrt(max(0.0, 1.0 - nx * nx)))

    # Fill clay body (front/side wall + top rim)
    for (x, y) in sorted(body_mask):
        is_edge = any(
            (x + dx, y + dy) not in body_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            pset(img, x, y, brick[0])
            continue

        d_top = ellipse_dist(x, y, cx, 9.0, 12.5, 5.8)
        if d_top <= 1.0:
            # Thick rounded terracotta top rim
            ang_light = -0.65 * ((x - cx) / 12.5) - 0.55 * ((y - 9.0) / 5.8)
            if d_top > 0.80 and y > 9.0:
                # Front lip highlight of top rim
                if x < 14:
                    col = brick[6]
                elif x < 20:
                    col = brick[5]
                else:
                    col = brick[3]
            else:
                if ang_light > 0.25:
                    col = brick[6]
                elif ang_light > -0.05:
                    col = brick[5]
                elif ang_light > -0.35:
                    col = brick[4]
                else:
                    col = brick[3]
            pset(img, x, y, col)
        else:
            # Curved front/side clay oven wall (solid clay, NO front arch)
            nx = (x - cx) / 13.0
            ny = (y - 13.0) / 15.0
            d_under_rim = ellipse_dist(x, y - 1.0, cx, 9.0, 12.5, 5.8)

            if d_under_rim <= 1.03 and y <= 16:
                # Subtle shadow crease directly under overhanging top lip
                col = brick[2] if nx < 0.2 else brick[1]
            else:
                by = band_y(x)
                if y == by:
                    # Raised molded terracotta band
                    if nx < -0.15:
                        col = brick[6] if nx > -0.65 else brick[5]
                    elif nx < 0.35:
                        col = brick[4]
                    else:
                        col = brick[3]
                elif y == by + 1:
                    # Underside groove of molded band
                    col = brick[2] if nx < 0.1 else brick[1]
                else:
                    if -0.72 <= nx <= -0.22 and ny < 0.62:
                        col = brick[6] if (-0.56 <= nx <= -0.34 and ny < 0.36) else brick[5]
                    elif nx < -0.72:
                        col = brick[4] if ny < 0.65 else brick[3]
                    elif nx <= 0.16:
                        col = brick[4] if ny < 0.72 else brick[3]
                    elif nx <= 0.50:
                        col = brick[3] if ny < 0.68 else brick[2]
                    else:
                        col = brick[2] if ny < 0.55 else brick[1]
            pset(img, x, y, col)

    # Artisanal kiln texture & subtle clay flecks on left/center wall
    flecks = [
        (7, 18, aka[5]),
        (9, 22, brick[3]),
        (11, 17, brick[5]),
        (13, 24, brick[2]),
        (14, 19, aka[4]),
        (6, 21, brick[3]),
        (12, 22, brick[3]),
    ]
    for fx, fy, fcol in flecks:
        if (fx, fy) in body_mask:
            pset(img, fx, fy, fcol)

    # 3. Small closed iron side door on the lower right side (offset, curved with cylinder, flush closed)
    for x in range(17, 25):
        dy = round(-0.32 * (x - 17))
        y_top = 20 + dy
        y_bot = 25 + dy
        # Whisper of soot above closed seam
        if (x, y_top - 1) in body_mask and x in (19, 20, 21, 22):
            pset(img, x, y_top - 1, brick[1])
        for y in range(y_top, y_bot + 1):
            if (x, y) not in body_mask:
                continue
            if x in (17, 24) or y in (y_top, y_bot):
                pset(img, x, y, steel[0])
            else:
                if y == y_top + 1:
                    pset(img, x, y, steel[4] if x <= 20 else steel[3])
                elif y == y_bot - 1:
                    pset(img, x, y, steel[2] if x <= 19 else steel[1])
                else:
                    pset(img, x, y, steel[3] if x <= 20 else steel[2])

    # Small side-door latch on left & hinge knuckles on right
    pset(img, 17, 22, steel[4])
    pset(img, 18, 22, steel[5])
    pset(img, 18, 23, steel[1])
    pset(img, 24, 19, steel[3])
    pset(img, 24, 21, steel[3])

    # 4. Open top pit filled with hot lumpy coals & glowing embers
    coal_shades = [kuro[0], kuro[1], kuro[2], kuro[3], kuro[1], kuro[2]]
    for y in range(4, 15):
        for x in range(5, 27):
            d_pit = ellipse_dist(x, y, cx, 9.1, 9.7, 4.2)
            if d_pit <= 1.0:
                d_inner = ellipse_dist(x, y, cx, 9.6, 9.1, 3.7)
                if d_pit > 0.84:
                    # Inner rim lip outline
                    pset(img, x, y, brick[0] if y >= 9 else brick[1])
                elif d_inner > 1.0 and y < 9:
                    # Visible inner back terracotta wall (left shaded, right catches top-left light)
                    pset(img, x, y, brick[1] if x < 15 else brick[3])
                else:
                    # Lumpy charcoal chunks
                    idx = ((x // 2) * 7 + (y // 2) * 13 + (x + y)) % len(coal_shades)
                    pset(img, x, y, coal_shades[idx])

    # Scattered asymmetric ember glints between coal chunks
    embers = [
        (8, 10, orange[4]),
        (9, 10, red[3]),
        (15, 7, orange[4]),
        (14, 8, red[3]),
        (16, 8, orange[3]),
        (18, 11, orange[5]),
        (19, 11, red[4]),
        (22, 10, orange[3]),
        (10, 11, red[3]),
    ]
    for ex, ey, ecol in embers:
        pset(img, ex, ey, ecol)

    # 5. Three asymmetric split golden baked potatoes nestled in the hot coals
    # Potato 1: upper-left horizontal oval (x=7..13, y=6..9)
    p1 = {
        (8, 6): wood[2], (9, 6): wood[4], (10, 6): wood[4], (11, 6): wood[3], (12, 6): wood[1],
        (7, 7): wood[3], (8, 7): yellow[4], (9, 7): cream[6], (10, 7): yellow[5], (11, 7): yellow[4], (12, 7): orange[4], (13, 7): wood[1],
        (7, 8): wood[2], (8, 8): orange[4], (9, 8): yellow[4], (10, 8): yellow[5], (11, 8): yellow[3], (12, 8): wood[3], (13, 8): wood[0],
        (8, 9): wood[0], (9, 9): wood[1], (10, 9): wood[2], (11, 9): wood[1], (12, 9): wood[0],
    }
    for (px, py), pcol in p1.items():
        pset(img, px, py, pcol)

    # Potato 2: right-side angled oval (x=17..23, y=6..10)
    p2 = {
        (18, 6): wood[2], (19, 6): wood[4], (20, 6): wood[3], (21, 6): wood[1],
        (17, 7): wood[3], (18, 7): yellow[4], (19, 7): cream[6], (20, 7): yellow[5], (21, 7): orange[4], (22, 7): wood[1],
        (17, 8): wood[2], (18, 8): wood[3], (19, 8): yellow[4], (20, 8): yellow[5], (21, 8): yellow[4], (22, 8): yellow[3], (23, 8): wood[1],
        (18, 9): wood[0], (19, 9): wood[2], (20, 9): orange[4], (21, 9): yellow[3], (22, 9): wood[2], (23, 9): wood[0],
        (19, 10): wood[0], (20, 10): wood[1], (21, 10): wood[1], (22, 10): wood[0],
    }
    for (px, py), pcol in p2.items():
        pset(img, px, py, pcol)

    # Potato 3: front-center-left nestled oval (x=11..17, y=9..12)
    p3 = {
        (12, 9): wood[2], (13, 9): wood[4], (14, 9): wood[4], (15, 9): wood[3], (16, 9): wood[1],
        (11, 10): wood[3], (12, 10): yellow[4], (13, 10): cream[6], (14, 10): yellow[5], (15, 10): yellow[4], (16, 10): orange[4], (17, 10): wood[1],
        (11, 11): wood[1], (12, 11): orange[4], (13, 11): yellow[4], (14, 11): yellow[5], (15, 11): yellow[3], (16, 11): wood[2], (17, 11): wood[0],
        (12, 12): wood[0], (13, 12): wood[1], (14, 12): wood[2], (15, 12): wood[1], (16, 12): wood[0],
    }
    for (px, py), pcol in p3.items():
        pset(img, px, py, pcol)

    return img


def draw_birch_fan() -> Image.Image:
    """Draw 32x16 round white birch bark hand fan with smooth circular rim, sparse birch lenticels, and short wooden handle lying flat in 3/4 view."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    white = C["white"]
    cream = C["cream"]
    wood = C["wood"]
    cedar = C["cedar"]
    straw = C["straw"]
    ink = C["ink"]
    asphalt = C["asphalt"]
    pave = C["pavement"]

    cx, cy = 11.0, 6.5
    rx, ry = 9.4, 5.75

    # 1. Soft opaque contact shadow under the birch disc and wooden handle
    for y in range(2, 16):
        for x in range(3, 22):
            d_sh = ellipse_dist(x, y, cx + 0.8, cy + 2.7, 9.2, 5.55)
            if d_sh <= 1.0:
                pset(img, x, y, ink[0] if d_sh < 0.72 else pave[0])

    for x in range(20, 30):
        yc = 8.2 + 0.20 * (x - 19)
        y_sh = round(yc - 2.0) + 5
        pset(img, x, y_sh, ink[0] if 21 <= x <= 27 else pave[0])

    # 2. Smooth circular birch bark disc: 3/4 front thickness (inner tan bark edge) + white birch top plane
    top_mask: set[tuple[int, int]] = set()
    thick_mask: set[tuple[int, int]] = set()

    for y in range(0, 16):
        for x in range(1, 23):
            if ellipse_dist(x, y, cx, cy, rx, ry) <= 1.0:
                top_mask.add((x, y))
            if ellipse_dist(x, y, cx, cy + 1.65, rx, ry) <= 1.0:
                thick_mask.add((x, y))

    full_disc = top_mask | thick_mask

    # Render front thickness strip of the flat birch bark disc
    for (x, y) in sorted(full_disc - top_mask):
        is_bot_edge = any(
            (x + dx, y + dy) not in full_disc
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_bot_edge:
            pset(img, x, y, cream[0])
        else:
            pset(img, x, y, cream[2] if x < 12 else cream[1])

    # Render smooth foreshortened circular white birch bark top face
    for (x, y) in sorted(top_mask):
        is_top_edge = any(
            (x + dx, y + dy) not in top_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_top_edge:
            # Darkest shade of white/cream ramp along material boundary
            if (x, y + 1) in (full_disc - top_mask):
                pset(img, x, y, white[2] if x < 13 else white[1])
            else:
                pset(img, x, y, white[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -0.60 * nx - 0.55 * ny
        if light > 0.28:
            col = white[6]
        elif light > -0.18:
            col = white[5]
        elif light > -0.45:
            col = cream[5] if (x + y) % 5 == 0 else white[4]
        else:
            col = white[3]
        pset(img, x, y, col)

    # Sparse, asymmetric natural birch bark lenticel dashes (no ribs, no spine)
    birch_marks = [
        (7, 4, ink[1]), (8, 4, ink[0]), (9, 4, asphalt[2]), (10, 4, white[2]),
        (12, 5, white[2]), (13, 5, asphalt[2]), (14, 5, ink[1]),
        (5, 7, ink[1]), (6, 7, asphalt[2]), (7, 7, white[2]),
        (10, 8, white[2]), (11, 8, ink[0]), (12, 8, ink[1]),
        (14, 9, asphalt[3]), (15, 9, white[2]),
        (8, 10, asphalt[2]), (9, 10, ink[1]),
    ]
    for mx, my, mcol in birch_marks:
        if (mx, my) in top_mask:
            pset(img, mx, my, mcol)

    # 3. Short turned wooden handle gripping the right edge with a small split-wood collar (no central spine)
    # Clamp overlap on right edge (x=18..21)
    for y in range(7, 11):
        if y in (7, 10):
            pset(img, 18, y, wood[0])
        elif y == 8:
            pset(img, 18, y, wood[5])
        else:
            pset(img, 18, y, wood[3])

    for x in range(19, 22):
        for y in range(6, 12):
            if y in (6, 11):
                pset(img, x, y, wood[0])
            elif y == 7:
                pset(img, x, y, wood[4] if x == 21 else wood[6])
            elif y == 8:
                pset(img, x, y, wood[3] if x == 21 else wood[5])
            elif y == 9:
                pset(img, x, y, wood[2] if x == 21 else wood[3])
            else:
                pset(img, x, y, wood[1])

    # Small wooden pin riveting the collar to the birch disc
    pset(img, 19, 8, straw[4])

    # Cylindrical wooden handle shaft (x=22..28) angling slightly down-right in 3/4 view
    for x in range(22, 29):
        yc = 8.2 + 0.20 * (x - 19)
        yt = round(yc - 2.0)
        pset(img, x, yt, wood[0])
        pset(img, x, yt + 1, wood[4] if x == 28 else cedar[5])
        pset(img, x, yt + 2, wood[4] if x in (24, 27, 28) else wood[5])
        pset(img, x, yt + 3, wood[2] if x < 28 else wood[1])
        pset(img, x, yt + 4, wood[0])

    # Rounded handle butt cap at x=29
    pset(img, 29, 8, wood[0])
    pset(img, 29, 9, wood[0])
    pset(img, 29, 10, wood[3])
    pset(img, 29, 11, wood[1])
    pset(img, 29, 12, wood[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-potato-roaster", (32, 32), draw_potato_roaster()),
        ("fa-camp-birch-fan", (32, 16), draw_birch_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()