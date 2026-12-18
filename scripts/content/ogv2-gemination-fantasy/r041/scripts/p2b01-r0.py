import math
import os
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
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def put_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def clear_px(img: Image.Image, x: int, y: int) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (0, 0, 0, 0))


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, rgb)


def outline_4neighbor(mask: set[tuple[int, int]]) -> set[tuple[int, int]]:
    border = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def draw_giants_iron_comb() -> Image.Image:
    """32x32: Broad iron comb leaning against a low block, five blunt silver teeth,
    solid black spine, and loop handle at one end."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    # Shadow under low wooden block (x=9..31, y=22..24)
    fill_rect(img, 10, 23, 30, 23, ink[0])
    fill_rect(img, 11, 24, 29, 24, pave[0])
    put_px(img, 31, 23, pave[0])

    # Contact shadow pads under each of the 5 blunt teeth on the floor (y=29..30)
    tooth_xs = [5, 10, 15, 20, 25]
    for tx in tooth_xs:
        fill_rect(img, tx, 29, tx + 3, 29, ink[0])
        fill_rect(img, tx + 1, 30, tx + 2, 30, pave[0])

    # 2. Low wooden block in back (x=9..31, y=3..22)
    # Protrudes clearly above the comb (y=3..8) and 3px to the right (x=29..31)
    # Top outline
    fill_rect(img, 10, 3, 30, 3, wood[0])
    # Top plane (y=4..8)
    for y in range(4, 9):
        put_px(img, 9, y, wood[0])
        put_px(img, 31, y, wood[0])
        for x in range(10, 31):
            if x < 17 and y <= 5:
                c = wood[6]
            elif x < 24:
                c = wood[5]
            else:
                c = wood[4]
            put_px(img, x, y, c)

    # Top plane wood grain & small split detail
    fill_rect(img, 12, 5, 18, 5, wood[4])
    fill_rect(img, 16, 4, 22, 4, wood[6])
    fill_rect(img, 11, 7, 17, 7, wood[4])
    fill_rect(img, 21, 6, 26, 6, wood[3])
    put_px(img, 27, 6, wood[2])
    put_px(img, 26, 5, wood[4])
    # Front-top bevel edge of block (visible at x=29..30 to the right of the comb)
    put_px(img, 29, 8, wood[6])
    put_px(img, 30, 8, wood[5])

    # Front vertical face of low block (y=9..21)
    for y in range(9, 22):
        put_px(img, 9, y, wood[0])
        put_px(img, 31, y, wood[0])
        for x in range(10, 31):
            if y <= 12:
                c = wood[3] if x < 29 else wood[3]
            elif y <= 17:
                c = wood[2]
            else:
                c = wood[1]
            # Protruding right face shading & horizontal wood grain
            if x == 29:
                c = wood[4] if y == 9 else (wood[3] if y < 17 else wood[2])
            elif x == 30:
                c = wood[3] if y < 14 else (wood[2] if y < 19 else wood[1])
            put_px(img, x, y, c)

    # Wood grain ticks on protruding right front face of block
    put_px(img, 29, 12, wood[2])
    put_px(img, 30, 12, wood[1])
    put_px(img, 29, 17, wood[1])
    put_px(img, 30, 17, wood[1])
    # Cast shadow on block directly behind comb spine & teeth
    fill_rect(img, 10, 17, 28, 18, wood[1])
    # Bottom outline of low block
    fill_rect(img, 9, 22, 31, 22, wood[0])

    # 3. Broad Iron Comb: Solid Black Spine (x=5..28, y=8..16)
    fill_rect(img, 6, 8, 27, 8, kuro[0])
    for y in range(9, 16):
        put_px(img, 5, y, kuro[0])
        put_px(img, 28, y, kuro[0])

    # Spine 3/4 top plane (y=9..11)
    for x in range(6, 28):
        # y=9 back-top highlight
        c9 = kuro[5] if x < 16 else (kuro[4] if x < 24 else kuro[3])
        # y=10 mid-top plane
        c10 = kuro[4] if x < 15 else (kuro[3] if x < 23 else kuro[2])
        # y=11 front-top bevel ridge catching top-left forge light
        c11 = kuro[6] if x < 12 else (kuro[5] if x < 20 else kuro[4])
        put_px(img, x, 9, c9)
        put_px(img, x, 10, c10)
        put_px(img, x, 11, c11)

    # Spine solid black front face (y=12..15)
    for y in range(12, 16):
        for x in range(6, 28):
            if y == 12:
                c = kuro[3] if x < 11 else (kuro[2] if x < 21 else kuro[1])
            elif y in (13, 14):
                c = kuro[2] if x < 14 else (kuro[1] if x < 25 else kuro[0])
            else:
                c = kuro[1] if x < 18 else kuro[0]
            put_px(img, x, y, c)

    # Forged iron rivets along black spine front face
    for rx in (8, 16, 24):
        put_px(img, rx, 13, kuro[4])
        put_px(img, rx, 14, kuro[0])

    # Spine bottom outline
    fill_rect(img, 5, 16, 28, 16, kuro[0])

    # 4. Forged Loop Handle at left end of spine (x=0..5, y=9..17)
    fill_rect(img, 1, 9, 5, 9, kuro[0])
    # y=10 top thickness of loop ring
    put_px(img, 0, 10, kuro[0])
    put_px(img, 1, 10, kuro[5])
    put_px(img, 2, 10, kuro[5])
    put_px(img, 3, 10, kuro[4])
    put_px(img, 4, 10, kuro[4])
    put_px(img, 5, 10, kuro[3])
    # y=11 upper inner hole outline
    put_px(img, 0, 11, kuro[0])
    put_px(img, 1, 11, kuro[4])
    fill_rect(img, 2, 11, 4, 11, kuro[0])
    put_px(img, 5, 11, kuro[3])
    # y=12..14 outer bar + open 2x3 transparent hole (x=3..4)
    for y in (12, 13, 14):
        put_px(img, 0, y, kuro[0])
        put_px(img, 1, y, kuro[4] if y == 12 else kuro[3])
        put_px(img, 2, y, kuro[0])
        clear_px(img, 3, y)
        clear_px(img, 4, y)
        put_px(img, 5, y, kuro[0])
    # y=15 lower inner hole outline
    put_px(img, 0, 15, kuro[0])
    put_px(img, 1, 15, kuro[2])
    fill_rect(img, 2, 15, 4, 15, kuro[0])
    put_px(img, 5, 15, kuro[2])
    # y=16 bottom front thickness of loop ring
    put_px(img, 0, 16, kuro[0])
    put_px(img, 1, 16, kuro[2])
    put_px(img, 2, 16, kuro[2])
    put_px(img, 3, 16, kuro[2])
    put_px(img, 4, 16, kuro[1])
    put_px(img, 5, 16, kuro[0])
    # y=17 rounded bottom outline of loop
    fill_rect(img, 1, 17, 4, 17, kuro[0])

    # 5. Five Blunt Silver Teeth leaning forward onto floor (y=17..28)
    for idx, tx in enumerate(tooth_xs):
        for y in range(17, 29):
            if y == 28:
                # Flat blunt bottom outline
                fill_rect(img, tx, y, tx + 3, y, steel[0])
                continue

            put_px(img, tx, y, steel[0])
            put_px(img, tx + 3, y, steel[0])

            if y == 17:
                # Root shadow under black spine overhang
                c_left, c_right = steel[3], steel[2]
            elif 18 <= y <= 21:
                # Upper inclined silver plane catching bright top-left light
                if idx <= 2:
                    c_left, c_right = steel[6], steel[5]
                elif idx == 3:
                    c_left, c_right = steel[6], steel[4]
                else:
                    c_left, c_right = steel[5], steel[4]
            elif 22 <= y <= 24:
                # Lower inclined silver plane
                if idx <= 1:
                    c_left, c_right = steel[6] if y == 22 else steel[5], steel[4]
                elif idx <= 3:
                    c_left, c_right = steel[5], steel[4]
                else:
                    c_left, c_right = steel[5], steel[3]
            elif y == 25:
                # Crisp bevel ridge at blunt tip bend
                c_left = steel[6] if idx <= 3 else steel[5]
                c_right = steel[5] if idx <= 2 else steel[4]
            elif y == 26:
                # Upper vertical row of blunt end-face
                c_left = steel[4] if idx <= 1 else steel[3]
                c_right = steel[2]
            else:  # y == 27
                # Lower vertical row of blunt end-face
                c_left = steel[2]
                c_right = steel[1]

            put_px(img, tx + 1, y, c_left)
            put_px(img, tx + 2, y, c_right)

    return img


def draw_forge_bucket_seat() -> Image.Image:
    """32x32: Round oxblood leather seat caps an upturned iron bucket,
    with its thick bail folded down across the flared front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    maple = PAL["maple"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    cx = 15.5

    # 1. Ground contact shadow under flared bucket mouth (y=24..30)
    for y in range(23, 31):
        for x in range(2, 30):
            d = math.hypot((x - cx) / 12.6, (y - 26.3) / 4.1)
            if d <= 0.85:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, pave[0])

    # 2. Upturned Flared Iron Bucket Body (union of ellipses from top to wide flared mouth)
    bucket_info: dict[tuple[int, int], tuple[float, float]] = {}
    steps = 220
    for s in range(steps + 1):
        t = s / steps
        cy_t = 11.0 + t * (24.5 - 11.0)
        rx_t = 8.6 + t * (11.6 - 8.6)
        ry_t = 2.6 + t * (3.8 - 2.6)
        y_min = max(0, int(math.floor(cy_t - ry_t - 1)))
        y_max = min(31, int(math.ceil(cy_t + ry_t + 1)))
        x_min = max(0, int(math.floor(cx - rx_t - 1)))
        x_max = min(31, int(math.ceil(cx + rx_t + 1)))
        for y in range(y_min, y_max + 1):
            dy = (y - cy_t) / ry_t
            if abs(dy) > 1.0:
                continue
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx_t
                if dx * dx + dy * dy <= 1.0:
                    # Keep front-most / lowest t on visible front surface
                    prev = bucket_info.get((x, y))
                    if prev is None or t > prev[0]:
                        bucket_info[(x, y)] = (t, dx)

    bucket_mask = set(bucket_info.keys())
    bucket_outline = outline_4neighbor(bucket_mask)

    for (x, y), (t, u) in bucket_info.items():
        if (x, y) in bucket_outline:
            put_px(img, x, y, kuro[0])
            continue

        # Base cylindrical shading from top-left light
        if u < -0.74:
            shade = 2
        elif u < -0.52:
            shade = 4
        elif u < -0.22:
            shade = 5
        elif u < 0.14:
            shade = 3
        elif u < 0.52:
            shade = 2
        else:
            shade = 1

        # Forged mid-body horizontal hoop (0.37 <= t <= 0.48)
        if 0.37 <= t <= 0.45:
            shade = min(6, shade + 1)
        elif 0.45 < t <= 0.50:
            shade = max(1, shade - 1)

        # Thick rolled bottom mouth rim resting on floor (t >= 0.86)
        if 0.81 <= t < 0.87:
            shade = max(1, shade - 1)
        elif t >= 0.87:
            shade = min(6, shade + 1)

        # Vertical riveted bucket seam on right-front
        if 0.25 <= u <= 0.31 and 0.15 < t < 0.81:
            shade = max(1, shade - 1)

        put_px(img, x, y, kuro[shade])

    # Small iron rivets beside the vertical seam
    put_px(img, 18, 16, kuro[5])
    put_px(img, 18, 21, kuro[4])

    # Cast shadow on upper bucket wall right beneath leather cap skirt
    for x in range(7, 25):
        cy_cap_bot = 10.0 + 4.3 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 9.5) ** 2))
        for y in (int(round(cy_cap_bot)) + 1, int(round(cy_cap_bot)) + 2):
            if (x, y) in bucket_mask and (x, y) not in bucket_outline:
                put_px(img, x, y, kuro[1] if y == int(round(cy_cap_bot)) + 2 else kuro[0])

    # 3. Side Trunnion Lugs & Thick Bail Folded Down Across the Flared Front
    # Side lugs at y=16..19 on left (x=4..6) and right (x=25..27)
    fill_rect(img, 4, 16, 6, 19, steel[0])
    put_px(img, 5, 17, steel[5])
    put_px(img, 5, 18, steel[3])
    put_px(img, 6, 17, steel[4])
    put_px(img, 6, 18, steel[2])

    fill_rect(img, 25, 16, 27, 19, steel[0])
    put_px(img, 25, 17, steel[3])
    put_px(img, 25, 18, steel[2])
    put_px(img, 26, 17, steel[2])
    put_px(img, 26, 18, steel[1])

    # Thick bail curve sampled across angle theta in [0, pi]
    bail_core: set[tuple[int, int]] = set()
    arc_steps = 180
    for i in range(arc_steps + 1):
        th = math.pi * (i / arc_steps)
        bx = cx - 10.4 * math.cos(th)
        by = 17.6 + 6.0 * math.sin(th)
        # Thicker central forged grip swell across the front center
        rad = 1.25 if 0.32 * math.pi <= th <= 0.68 * math.pi else 0.95
        for y in range(int(by - 2), int(by + 3)):
            for x in range(int(bx - 2), int(bx + 3)):
                if math.hypot(x - bx, y - by) <= rad:
                    bail_core.add((x, y))

    # 1px outline around bail core using steel[0], plus drop shadow onto bucket below
    bail_outline: set[tuple[int, int]] = set()
    for x, y in bail_core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in bail_core:
                bail_outline.add(nb)

    # Drop shadow on bucket wall 1px below bail outline
    for x, y in bail_outline:
        below = (x, y + 1)
        if below in bucket_mask and below not in bucket_outline and below not in bail_core and below not in bail_outline:
            put_px(img, below[0], below[1], kuro[0])

    for x, y in bail_outline:
        put_px(img, x, y, steel[0])

    for x, y in sorted(bail_core, key=lambda p: (p[1], p[0])):
        is_top_edge = (x, y - 1) not in bail_core
        u = (x - cx) / 10.5
        if is_top_edge:
            c = steel[6] if u < 0.25 else (steel[5] if u < 0.65 else steel[4])
        else:
            c = steel[5] if u < -0.2 else (steel[4] if u < 0.35 else steel[3])
        # Collar rings framing the thick central bail grip (x=12 and x=19)
        if x in (12, 19):
            c = steel[3] if is_top_edge else steel[2]
        put_px(img, x, y, c)

    # 4. Round Oxblood Leather Seat Cap (y=2..14, x=6..25)
    cap_mask: set[tuple[int, int]] = set()
    top_plane_mask: set[tuple[int, int]] = set()

    for y in range(2, 16):
        for x in range(5, 27):
            # Top ellipse of cushion
            d_top = ((x - cx) / 9.4) ** 2 + ((y - 6.7) / 4.2) ** 2
            if d_top <= 1.0:
                top_plane_mask.add((x, y))
                cap_mask.add((x, y))
            # Side skirt wrapping bucket top
            for s in range(1, 31):
                t = s / 30.0
                cy_s = 6.7 + t * 3.1
                rx_s = 9.4 + t * 0.2
                ry_s = 4.2 + t * 0.2
                if ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    cap_mask.add((x, y))

    cap_outline = outline_4neighbor(cap_mask)

    for x, y in cap_mask:
        if (x, y) in cap_outline:
            put_px(img, x, y, maple[0])
            continue

        u = (x - cx) / 9.5
        if (x, y) in top_plane_mask:
            # Plump domed oxblood leather top plane lit from top-left
            dist_hl = math.hypot((x - 12.0) / 1.35, (y - 5.1) / 1.0)
            if dist_hl < 2.1:
                c = maple[5]
            elif dist_hl < 4.3:
                c = maple[4]
            elif dist_hl < 7.4:
                c = maple[3]
            else:
                c = maple[2]

            # Crisp front-top cushion welt highlight along lower boundary of top plane
            if (x, y + 1) not in top_plane_mask and y >= 8:
                c = maple[5] if u < -0.15 else (maple[4] if u < 0.35 else maple[3])
            put_px(img, x, y, c)
        else:
            # Vertical curved leather skirt capping bucket top
            if u < -0.35:
                c = maple[3]
            elif u < 0.28:
                c = maple[2]
            else:
                c = maple[1]
            put_px(img, x, y, c)

    # Tufted center button & stitch creases on leather top plane
    put_px(img, 15, 6, maple[1])
    put_px(img, 16, 6, maple[2])
    put_px(img, 15, 7, maple[2])
    put_px(img, 16, 7, maple[4])
    for sx, sy in ((13, 5), (14, 5), (17, 5), (18, 5), (13, 8), (18, 8)):
        put_px(img, sx, sy, maple[2])

    # Brass/gold upholstery tacks along leather cap skirt
    tacks = [(8, 11, yellow[4]), (12, 12, yellow[4]), (16, 13, yellow[3]), (20, 12, yellow[3]), (23, 11, yellow[2])]
    for tx, ty, tc in tacks:
        if (tx, ty) in cap_mask and (tx, ty) not in cap_outline:
            put_px(img, tx, ty, tc)

    return img


def build_anchor_masks(cx_shank: int, side: int) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    """Returns (full_anchor_mask, fluke_top_plane_mask) for one squat iron anchor.
    side = -1 for left anchor (outer fluke turns left), +1 for right anchor (outer fluke turns right)."""
    mask_img = Image.new("L", (48, 32), 0)
    draw = ImageDraw.Draw(mask_img)

    # Squat vertical shank & pointed crown at floor (y=16..28)
    draw.rectangle([cx_shank - 2, 16, cx_shank + 2, 26], fill=255)
    draw.rectangle([cx_shank - 1, 27, cx_shank + 1, 27], fill=255)
    draw.rectangle([cx_shank - 1, 28, cx_shank + 1, 28], fill=255)

    # Heavy horizontal anchor stock / collar cradling the plank (y=16..18)
    draw.rectangle([cx_shank - 5, 16, cx_shank + 5, 18], fill=255)
    draw.rectangle([cx_shank - 5, 16, cx_shank - 4, 19], fill=255)
    draw.rectangle([cx_shank + 4, 16, cx_shank + 5, 19], fill=255)

    # Curved arms sweeping from crown into outward-turned broad spade flukes
    if side == -1:
        # Left anchor (cx=11): outer fluke turns outward left (x=2..8), inner fluke right (x=13..19)
        draw.rectangle([7, 24, 10, 27], fill=255)
        draw.rectangle([12, 24, 14, 27], fill=255)
        outer_poly = [(2, 25), (6, 21), (8, 23), (8, 27), (6, 28), (3, 28), (2, 26)]
        inner_poly = [(19, 25), (15, 22), (13, 23), (13, 27), (15, 28), (18, 28), (19, 26)]
        outer_top = [(3, 25), (6, 22), (7, 23), (7, 25), (5, 26)]
        inner_top = [(18, 25), (15, 23), (14, 24), (14, 25), (16, 26)]
    else:
        # Right anchor (cx=36): outer fluke turns outward right (x=39..45), inner fluke left (x=28..34)
        draw.rectangle([37, 24, 40, 27], fill=255)
        draw.rectangle([33, 24, 35, 27], fill=255)
        outer_poly = [(45, 25), (41, 21), (39, 23), (39, 27), (41, 28), (44, 28), (45, 26)]
        inner_poly = [(28, 25), (32, 22), (34, 23), (34, 27), (32, 28), (29, 28), (28, 26)]
        outer_top = [(44, 25), (41, 22), (40, 23), (40, 25), (42, 26)]
        inner_top = [(29, 25), (32, 23), (33, 24), (33, 25), (31, 26)]

    draw.polygon(outer_poly, fill=255)
    draw.polygon(inner_poly, fill=255)

    top_img = Image.new("L", (48, 32), 0)
    top_draw = ImageDraw.Draw(top_img)
    top_draw.polygon(outer_top, fill=255)
    top_draw.polygon(inner_top, fill=255)

    full_mask = {
        (x, y)
        for y in range(32)
        for x in range(48)
        if mask_img.getpixel((x, y)) > 0
    }
    fluke_top = {
        (x, y)
        for y in range(32)
        for x in range(48)
        if top_img.getpixel((x, y)) > 0 and (x, y) in full_mask
    }
    return full_mask, fluke_top


def draw_bent_anchor_bench() -> Image.Image:
    """48x32: A scorched oak plank rests across two squat iron anchors
    whose broad flukes turn outward against the floor."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows under both squat anchors and bench span (y=25..30)
    for y in range(25, 31):
        for x in range(1, 47):
            d_left = math.hypot((x - 10.5) / 9.8, (y - 27.6) / 2.6)
            d_right = math.hypot((x - 36.5) / 9.8, (y - 27.6) / 2.6)
            d = min(d_left, d_right)
            if d <= 0.80:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, pave[0])
            elif 19 <= x <= 28 and 27 <= y <= 28:
                put_px(img, x, y, pave[0])

    # 2. Two Squat Iron Anchors with Broad Flukes Turned Outward Against the Floor
    for cx_shank, side in ((11, -1), (36, 1)):
        anchor_mask, fluke_top = build_anchor_masks(cx_shank, side)
        anchor_outline = outline_4neighbor(anchor_mask)

        for x, y in anchor_mask:
            if (x, y) in anchor_outline:
                put_px(img, x, y, kuro[0])
                continue

            # Consistent global top-left lighting across both anchors
            dx = x - cx_shank
            if y <= 17:
                # Cast shadow directly beneath overhanging oak plank
                shade = 1
            elif (x, y) in fluke_top:
                # Broad flat 3/4 top plane of outward-turned spade flukes
                if y <= 23 or (dx < -3 and y <= 25) or (dx < 0 and x < 33 and y <= 24):
                    shade = 6 if x < 24 else 5
                else:
                    shade = 5 if x < 24 else 4
            elif abs(dx) <= 2 and 18 <= y <= 26:
                # Central squat vertical shank column
                if dx <= -1:
                    shade = 5
                elif dx == 0:
                    shade = 4 if y < 24 else 3
                else:
                    shade = 2
            elif y <= 19:
                # Cross-stock collar bar ends
                shade = 4 if dx < 0 else 2
            else:
                # Front thickness edge of flukes & lower curved arms against the floor
                if y >= 27:
                    shade = 1 if dx > 0 else 2
                else:
                    shade = 3 if dx < 0 else 2

            put_px(img, x, y, kuro[shade])

        # Specular rim catchlight on the upper-left bevel of the broad outer flukes
        if side == -1:
            put_px(img, 5, 22, kuro[6])
            put_px(img, 4, 23, kuro[6])
            put_px(img, 3, 24, kuro[5])
            put_px(img, 15, 23, kuro[5])
        else:
            put_px(img, 41, 22, kuro[6])
            put_px(img, 42, 23, kuro[5])
            put_px(img, 32, 23, kuro[5])

    # 3. Scorched Oak Plank resting across the two anchors (x=4..43, y=5..16)
    # Top plane: y=5..12 (8px tall, ~32% of 25px bench height); Front thickness: y=13..16 (4px)
    plank_mask: set[tuple[int, int]] = set()
    for y in range(5, 17):
        for x in range(4, 44):
            # 1px chamfered back corners & organic charred notch on front-right burn
            if y == 5 and x in (4, 43):
                continue
            if y == 5 and x in (27, 28):
                continue
            if y == 16 and x in (4, 43):
                continue
            plank_mask.add((x, y))

    plank_outline = outline_4neighbor(plank_mask)

    def scorch_dist(px: int, py: int) -> float:
        # Three organic forge-burn patches wrapping top plane & front edge
        d_main = math.hypot((px - 27.2) / 5.4, (py - 10.2) / 4.3)
        d_right = math.hypot((px - 42.5) / 4.0, (py - 8.8) / 5.4)
        d_left = math.hypot((px - 5.2) / 3.4, (py - 14.2) / 3.0)
        return min(d_main, d_right, d_left)

    for x, y in plank_mask:
        s = scorch_dist(x, y)
        if (x, y) in plank_outline:
            put_px(img, x, y, darkwood[0] if s < 0.98 else wood[0])
            continue

        # Healthy oak wood base shading + grain
        grain = math.sin(y * 1.85 + x * 0.13) + 0.55 * math.sin(x * 0.42 - y * 0.75)
        if y <= 11:
            # 3/4 Top plane of thick oak plank
            if x < 17 and y <= 8:
                base_idx = 6
            elif x < 33:
                base_idx = 5
            else:
                base_idx = 4

            if grain > 0.75 and x < 22:
                oak_col = cedar[5]
            elif grain < -0.55:
                oak_col = wood[max(2, base_idx - 1)]
            else:
                oak_col = wood[base_idx]
        elif y == 12:
            # Front-top edge bevel highlight between top plane and front thickness
            if x < 17:
                oak_col = cedar[5]
            elif x < 34:
                oak_col = wood[6]
            else:
                oak_col = wood[5]
        else:
            # Front vertical thickness face of oak slab (y=13..15)
            if y == 13:
                base_idx = 4 if x < 26 else 3
            elif y == 14:
                base_idx = 3 if x < 28 else 2
            else:
                base_idx = 2 if x < 22 else 1
            if grain < -0.5:
                base_idx = max(1, base_idx - 1)
            oak_col = wood[base_idx]

        # Apply forge scorching transitions (toasted amber -> singed brown -> cracked charcoal)
        if s < 0.42:
            if y == 12 and (x + y) % 2 == 0:
                col = kuro[1]
            else:
                col = darkwood[0] if (x * 3 + y) % 4 != 0 else darkwood[1]
        elif s < 0.68:
            col = darkwood[2] if y == 12 else darkwood[1]
        elif s < 0.90:
            if y == 12:
                col = darkwood[4]
            elif y <= 11:
                col = darkwood[3]
            else:
                col = darkwood[2]
        elif s < 1.12:
            col = floorwood[2] if y <= 12 else wood[2]
        else:
            col = oak_col

        put_px(img, x, y, col)

    # Oak knot swirl on left-center top plane
    put_px(img, 16, 8, wood[2])
    put_px(img, 15, 8, wood[3])
    put_px(img, 17, 8, wood[3])
    put_px(img, 16, 7, cedar[5])

    # Charred edge notch detail on front bevel inside main scorch patch
    put_px(img, 26, 12, darkwood[1])
    put_px(img, 27, 12, kuro[1])
    put_px(img, 28, 12, darkwood[2])

    # Heavy countersunk iron bolts pinning the oak plank over both anchors
    for bx in (10, 35):
        for by in (7, 10):
            put_px(img, bx, by, kuro[5])
            put_px(img, bx + 1, by, kuro[1])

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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-iron-comb", (32, 32), draw_giants_iron_comb()),
        ("fa-forge-bucket-seat", (32, 32), draw_forge_bucket_seat()),
        ("fa-bent-anchor-bench", (48, 32), draw_bent_anchor_bench()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()