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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_buckled_breastplate_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    cha = PAL["cha"]

    # 1. Opaque ground contact shadow
    hline(img, 7, 24, 28, asphalt[0])
    hline(img, 5, 26, 29, ink[0])
    put(img, 5, 29, asphalt[1])
    put(img, 26, 29, asphalt[1])
    hline(img, 8, 23, 30, asphalt[0])

    # 2. Open wicker bin: back braided rim & dark open cavity (3/4 top plane)
    # Oval rim opening occupies x=3..28, y=11..18
    for y in range(11, 18):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.8
            ny = (y - 14.5) / 3.6
            d = nx * nx + ny * ny
            if d <= 1.05:
                if y <= 13 and d >= 0.62:
                    # Braided back rim
                    twist = (x + y) % 3
                    if d >= 0.85:
                        put(img, x, y, wood[0])
                    elif x < 14:
                        put(img, x, y, cedar[4] if twist == 0 else cedar[3])
                    else:
                        put(img, x, y, cedar[2] if twist == 0 else wood[2])
                else:
                    # Dark open interior of bin
                    put(img, x, y, darkwood[0] if y >= 14 else darkwood[1])

    # Hint of scrap iron piece tucked inside left corner of open bin
    hline(img, 5, 7, 14, steel[2])
    put(img, 6, 13, steel[3])
    put(img, 5, 15, steel[1])

    # 3. Dented steel breastplate leaning out of the bin
    # Back-plate inner collar visible behind front gorget cutout (3/4 depth)
    draw.polygon([(11, 5), (20, 6), (20, 9), (11, 8)], fill=steel[1])
    hline(img, 12, 19, 4, steel[0])
    hline(img, 12, 19, 5, steel[2])
    hline(img, 13, 18, 6, steel[1])

    # Main breastplate silhouette (broad shoulders rising well above y=11 rim)
    torso_mask = set()
    # Left broad shoulder arch (x=7..12, y=2..8)
    for y in range(2, 9):
        x_left = 8 if y == 2 else 7
        x_right = 11 if y == 2 else (12 if y <= 5 else 13)
        for x in range(x_left, x_right + 1):
            torso_mask.add((x, y))

    # Right broad shoulder arch (x=19..25, y=3..9), tilted slightly right
    for y in range(3, 10):
        x_left = 20 if y == 3 else (19 if y <= 6 else 18)
        x_right = 23 if y == 3 else (24 if y <= 5 else 25)
        for x in range(x_left, x_right + 1):
            torso_mask.add((x, y))

    # Broad chest torso (y=6..17) with curved neck dip & subtle armhole cutouts
    for y in range(6, 18):
        if y == 6:
            xl, xr = 7, 24
        elif y in (7, 8):
            xl, xr = 8, 24  # slight armhole curve inward
        elif y in (9, 10):
            xl, xr = 8, 23
        elif y in (11, 12):
            xl, xr = 7, 24
        else:
            xl, xr = 6, 24
        for x in range(xl, xr + 1):
            # Carve out front neckline scoop at y=6..7, x=13..18
            if y == 6 and 13 <= x <= 18:
                continue
            if y == 7 and 14 <= x <= 17:
                continue
            torso_mask.add((x, y))

    # Base steel shading (top-left lighting + cylindrical chest volume)
    for (x, y) in torso_mask:
        # Check if on outer silhouette boundary of breastplate
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in torso_mask:
                is_edge = True
                break

        if is_edge:
            # Top shoulder planes catch light just inside dark steel outline
            if y <= 3 or (y == 6 and 13 <= x <= 18):
                put(img, x, y, steel[0])
            else:
                put(img, x, y, steel[0])
        else:
            # Interior volume shading
            if x <= 11:
                col = steel[5] if y <= 10 else steel[4]
            elif x <= 15:
                col = steel[4] if y <= 12 else steel[3]
            elif x <= 19:
                col = steel[3] if y <= 12 else steel[2]
            else:
                col = steel[2] if y <= 13 else steel[1]
            put(img, x, y, col)

    # Top plane thickness on both broad shoulders (3/4 top view)
    hline(img, 8, 11, 3, steel[6])
    hline(img, 8, 11, 4, steel[5])
    hline(img, 20, 23, 4, steel[5])
    hline(img, 20, 23, 5, steel[4])

    # Rolled steel collar & armhole bevel highlights
    for x, y in [(12, 6), (13, 7), (14, 8), (15, 8), (16, 8), (17, 8), (18, 7)]:
        put(img, x, y, steel[5] if x <= 16 else steel[4])
    for y in range(7, 11):
        put(img, 9, y, steel[5])
    for y in range(8, 11):
        put(img, 22, y, steel[3])

    # Specular highlight on upper-left pectoral dome
    for x, y in [(9, 8), (10, 8), (11, 8), (10, 9), (11, 9), (10, 10)]:
        put(img, x, y, steel[6])

    # Shoulder buckle rivets
    put(img, 10, 5, cha[6])
    put(img, 10, 6, cha[3])
    put(img, 21, 6, cha[5])
    put(img, 21, 7, cha[2])

    # Central vertical breastplate keel ridge, buckled 1px left by heavy dent
    for y in range(9, 17):
        rx = 14 if 10 <= y <= 12 else 15
        put(img, rx, y, steel[5] if y < 14 else steel[4])
        put(img, rx + 1, y, steel[2] if y < 14 else steel[1])

    # Heavy diagonal buckle / dent across chest (x=12..19, y=9..13)
    dent_dark = [(12, 10), (13, 10), (14, 11), (15, 11), (16, 12), (17, 12), (18, 12)]
    dent_mid = [(12, 9), (13, 9), (14, 10), (15, 10), (16, 11), (17, 11), (18, 11)]
    dent_rim = [(12, 11), (13, 11), (14, 12), (15, 12), (16, 13), (17, 13)]
    for x, y in dent_mid:
        put(img, x, y, steel[2])
    for x, y in dent_dark:
        put(img, x, y, steel[0] if 13 <= x <= 17 else steel[1])
    for x, y in dent_rim:
        put(img, x, y, steel[6] if x <= 14 else steel[5])
    # Warm copper forge-light glint on right end of dent rim & shoulder
    put(img, 18, 13, brick[5])
    put(img, 19, 13, orange[3])
    put(img, 23, 8, brick[4])
    put(img, 23, 9, rooftile[4])

    # Small secondary battle nick on left chest
    put(img, 10, 12, steel[1])
    put(img, 10, 13, steel[6])

    # 4. Woven wicker bin front body (y=17..28) & front braided rim (y=15..18)
    for y in range(17, 29):
        taper = (y - 17) // 4
        xl = 4 + taper
        xr = 27 - taper
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 28:
                put(img, x, y, wood[0])
                continue
            if y == 27:
                # Bottom braided foot band
                c = cedar[4] if x < 13 else (cedar[3] if x < 20 else wood[3])
                put(img, x, y, c)
                continue

            # Basket weave texture: alternating 2px horizontal strips + stake columns
            row_band = (y - 17) // 2
            phase = (x + row_band * 2) % 4
            is_gap = ((y - 17) % 2 == 1 and phase == 0) or (phase == 3)

            if x < 12:
                col = cedar[2] if is_gap else (cedar[5] if phase == 1 else cedar[4])
            elif x < 19:
                col = wood[3] if is_gap else (cedar[4] if phase == 1 else cedar[3])
            else:
                col = wood[1] if is_gap else (cedar[2] if phase == 1 else wood[3])
            put(img, x, y, col)

    # Front braided rim curving in front of lower breastplate (y=14..18)
    for x in range(3, 29):
        nx = (x - 15.5) / 12.5
        rim_y = int(round(14.3 + 2.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        twist = (x // 2) % 2
        # Upper outline of front rim
        put(img, x, rim_y - 1, cedar[0] if x < 18 else wood[0])
        # Lit top & rounded front of braided rim
        if x < 13:
            c_top = cedar[6] if twist == 0 else cedar[5]
            c_mid = cedar[4] if twist == 0 else cedar[3]
        elif x < 20:
            c_top = cedar[5] if twist == 0 else cedar[4]
            c_mid = cedar[3] if twist == 0 else cedar[2]
        else:
            c_top = cedar[3] if twist == 0 else cedar[2]
            c_mid = cedar[2] if twist == 0 else wood[2]
        put(img, x, rim_y, c_top)
        put(img, x, rim_y + 1, c_mid)
        # Tucked shadow directly beneath front rim overhang
        if 4 <= x <= 27:
            put(img, x, rim_y + 2, wood[1] if x < 18 else wood[0])

    # 5. Folded breastplate corner jutting over right-front rim, catching copper light
    # Diagonal fold crease from (19, 16) up-right to (24, 11), flap extending out to (26, 14)
    fold_outline = [
        (24, 10), (25, 11), (26, 12), (27, 13), (27, 14),
        (26, 15), (25, 16), (24, 17), (23, 17), (22, 17), (21, 16), (20, 16)
    ]
    for x, y in fold_outline:
        put(img, x, y, orange[0])

    # Diagonal crease line separating steel chest from folded copper-lit flap
    crease = [(19, 15), (20, 14), (21, 13), (22, 12), (23, 11), (24, 11)]
    for x, y in crease:
        put(img, x, y, steel[0])

    # Copper-lit interior facets of the folded triangular corner
    flap_bright = [(23, 12), (24, 12), (22, 13), (23, 13), (21, 14)]
    flap_glow = [(25, 12), (24, 13), (25, 13), (22, 14), (23, 14), (20, 15), (21, 15)]
    flap_mid = [(26, 13), (24, 14), (25, 14), (22, 15), (23, 15), (24, 15)]
    flap_deep = [(26, 14), (25, 15), (22, 16), (23, 16), (24, 16)]

    for x, y in flap_deep:
        put(img, x, y, orange[2])
    for x, y in flap_mid:
        put(img, x, y, orange[3])
    for x, y in flap_glow:
        put(img, x, y, orange[4])
    for x, y in flap_bright:
        put(img, x, y, orange[5])

    # Warm copper bounce-light & contact shadow on wicker rim right below folded corner
    put(img, 22, 18, wood[0])
    put(img, 23, 18, wood[0])
    put(img, 24, 18, orange[1])
    put(img, 25, 17, orange[2])

    return img


def draw_single_hex_nut(img, x0, y0, rng_seed):
    rng = random.Random(rng_seed)
    ibushi = PAL["ibushi"]
    kuro = PAL["kuro"]
    brick = PAL["brick"]
    cha = PAL["cha"]

    # 17px wide (dx=0..16), 13px tall (dy=0..12)
    # Top hexagonal plane: dy=0..5 (~42% of height), vertical front walls: 7px tall
    top_spans = {
        0: (5, 11),
        1: (2, 14),
        2: (0, 16),
        3: (0, 16),
        4: (2, 14),
        5: (5, 11),
    }

    # Front lower boundary of top hexagon per column dx
    front_ridge_y = {}
    for dx in range(17):
        if dx in (0, 1, 15, 16):
            front_ridge_y[dx] = 3
        elif dx in (2, 3, 4, 12, 13, 14):
            front_ridge_y[dx] = 4
        else:
            front_ridge_y[dx] = 5

    wall_h = 7

    # Draw vertical front facets first (3 distinct facets: left dx=0..4, center dx=5..11, right dx=12..16)
    for dx in range(17):
        y_start = front_ridge_y[dx] + 1
        y_end = front_ridge_y[dx] + wall_h
        for dy in range(y_start, y_end + 1):
            x, y = x0 + dx, y0 + dy
            rel_d = dy - y_start  # 0..6 down the vertical wall

            # Outer left, right, and bottom outlines
            if dx == 0 or dx == 16:
                put(img, x, y, ibushi[0])
                continue
            if dy == y_end:
                # Rust-red dark outline where rust meets front bottom edge
                is_rust_edge = (3 <= dx <= 10) or (dx in (12, 13))
                put(img, x, y, brick[0] if is_rust_edge else ibushi[0])
                continue

            # Facet shading + rust-red facets along front edges
            if dx <= 4:
                # Front-left angled facet (lit from top-left)
                if dx == 4:
                    # Vertical facet corner ridge catching warm rust light
                    col = brick[5] if rel_d <= 2 else (brick[4] if rel_d <= 4 else brick[3])
                elif rel_d >= 4 and dx >= 2:
                    col = brick[4] if rel_d == 4 else brick[3]
                else:
                    col = ibushi[5] if (dx <= 2 and rel_d <= 2) else ibushi[4]
                put(img, x, y, col)

            elif dx <= 11:
                # Front-center flat facet: palm-gray iron with prominent rust-red front bevels
                if rel_d == 0:
                    col = brick[5] if dx <= 8 else brick[4]
                elif rel_d == 1:
                    col = brick[4] if (dx <= 7 or dx == 11) else ibushi[4]
                elif rel_d >= 5:
                    col = brick[3] if dx <= 9 else brick[2]
                elif (dx + rel_d + rng.randint(0, 1)) % 4 == 0:
                    col = brick[3] if dx <= 8 else cha[2]
                else:
                    col = ibushi[4] if dx <= 7 else ibushi[3]
                put(img, x, y, col)

            else:
                # Front-right shaded facet (dx=12..15)
                if dx == 12:
                    # Right vertical facet corner ridge with dark oxidized rust
                    col = brick[3] if rel_d <= 2 else brick[2]
                elif rel_d <= 1 and dx <= 14:
                    col = brick[2] if rel_d == 0 else brick[1]
                else:
                    col = ibushi[2] if dx <= 13 else ibushi[1]
                put(img, x, y, col)

    # Draw broad hexagonal top plane (dy=0..5)
    for dy, (xl, xr) in top_spans.items():
        for dx in range(xl, xr + 1):
            x, y = x0 + dx, y0 + dy
            if dy == 0 or dx == xl or dx == xr:
                # Outer perimeter of top hexagon
                if dy == 5:
                    # Front top bevel ridge (bright chamfer / rust glint)
                    put(img, x, y, ibushi[6] if dx <= 8 else brick[5])
                elif dy == 4 and (dx == xl or dx == xr):
                    put(img, x, y, ibushi[5] if dx == xl else ibushi[2])
                else:
                    put(img, x, y, ibushi[0])
            elif dy == 5:
                # Front-top chamfer highlight
                put(img, x, y, ibushi[6] if dx <= 8 else brick[5])
            else:
                # Broad flat hexagonal rim surface
                if dy == 1:
                    col = ibushi[6] if dx <= 7 else (ibushi[5] if dx <= 11 else ibushi[4])
                elif dx <= 4:
                    col = ibushi[6] if (dy == 2 and dx <= 2) else ibushi[5]
                elif dx >= 12:
                    col = ibushi[4] if dy == 2 else ibushi[3]
                else:
                    col = ibushi[5] if dx <= 8 else ibushi[4]
                put(img, x, y, col)

    # Carve deep center hole (dx=5..11, dy=2..4) with internal thread highlights
    for dx in range(5, 12):
        # Top row of hole: deep overhang shadow under back rim
        put(img, x0 + dx, y0 + 2, ibushi[0] if dx in (5, 11) else kuro[0])
        # Middle row of hole: deep shadow on left, curved screw thread ridge on right
        if dx in (5, 6, 7):
            put(img, x0 + dx, y0 + 3, kuro[0])
        elif dx == 8:
            put(img, x0 + dx, y0 + 3, ibushi[1])
        elif dx in (9, 10):
            put(img, x0 + dx, y0 + 3, ibushi[3])
        else:
            put(img, x0 + dx, y0 + 3, ibushi[0])

    # Bottom row of hole (dx=6..10, dy=4) + lower thread ridge
    for dx in range(6, 11):
        if dx in (6, 7):
            put(img, x0 + dx, y0 + 4, kuro[0])
        elif dx in (8, 9):
            put(img, x0 + dx, y0 + 4, ibushi[2])
        else:
            put(img, x0 + dx, y0 + 4, ibushi[0])

    # Inner lip catch-light around front-right edge of hole
    put(img, x0 + 5, y0 + 4, ibushi[5])
    put(img, x0 + 11, y0 + 4, ibushi[5])


def draw_giant_hex_nuts():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    ibushi = PAL["ibushi"]
    kuro = PAL["kuro"]

    # Ground contact shadows under both giant nuts
    hline(img, 4, 14, 13, asphalt[0])
    hline(img, 6, 13, 14, ink[0])
    hline(img, 16, 28, 14, asphalt[0])
    hline(img, 18, 26, 15, ink[0])
    put(img, 17, 15, asphalt[0])
    put(img, 27, 15, asphalt[0])

    # Back-left giant nut (x=1..17, y=1..13)
    draw_single_hex_nut(img, 1, 1, rng_seed=101)

    # Ambient occlusion shadow cast onto Nut 1 just left of Nut 2 overlap (x=13)
    for y in range(5, 13):
        r, g, b, a = img.getpixel((13, y))
        if a == 255:
            put(img, 13, y, kuro[0] if y >= 7 else ibushi[1])

    # Front-right giant nut partly overlapping Nut 1 (x=14..30, y=2..14)
    draw_single_hex_nut(img, 14, 2, rng_seed=202)

    return img


def draw_copper_bath_pail():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]

    # 1. Soft opaque contact shadow beneath oval tub base
    hline(img, 8, 23, 29, ink[0])
    hline(img, 9, 22, 30, ink[0])
    put(img, 7, 29, asphalt[0])
    put(img, 24, 29, asphalt[0])
    put(img, 8, 30, cha[0])
    put(img, 23, 30, cha[0])

    # Scalloped high splashback crest profile y_top[x] for x in 3..28
    # Three distinct scallops: left peak (x=7..9, y=3), center peak (x=14..17, y=2), right peak (x=22..24, y=3)
    y_top = {
        3: 12,
        4: 8,
        5: 5,
        6: 4, 7: 3, 8: 3, 9: 3, 10: 4,
        11: 5,  # left scallop valley
        12: 4, 13: 3, 14: 2, 15: 2, 16: 2, 17: 2, 18: 3, 19: 4,
        20: 5,  # right scallop valley
        21: 4, 22: 3, 23: 3, 24: 3, 25: 4,
        26: 5,
        27: 8,
        28: 12,
    }

    # Low front rolled lip profile y_lip[x] sweeping down across the front
    y_lip = {}
    for x in range(3, 29):
        nx = (x - 15.5) / 12.6
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_lip[x] = int(round(13.0 + 5.6 * arc))

    # Inner back transition line where concave splashback meets deep open dark belly
    y_belly_top = {}
    for x in range(4, 28):
        nx = (x - 15.5) / 11.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_belly_top[x] = int(round(13.2 - 3.6 * arc))

    # 2. High scalloped splashback (inner concave copper wall + scalloped rolled crest)
    for x in range(3, 29):
        yt = y_top[x]
        yl = y_lip[x]
        for y in range(yt, yl + 1):
            # Outer side walls of splashback
            if x == 3 or x == 28 or y == yt:
                put(img, x, y, brick[0] if x > 18 else orange[0])
                continue

            # Rolled copper crest along scalloped top edge (1-2 px below yt)
            if y == yt + 1:
                # Left slopes of each scallop catch bright top-left copper highlight
                is_lit_crest = x in (5, 6, 7, 8, 12, 13, 14, 15, 16, 21, 22, 23)
                put(img, x, y, orange[5] if (is_lit_crest and x < 18) else (orange[4] if is_lit_crest else orange[3]))
                continue
            if y == yt + 2 and 5 <= x <= 26:
                put(img, x, y, orange[2] if x < 17 else brick[3])
                continue

            # Inner region: concave splashback wall above y_belly_top, open dark belly below
            ybt = y_belly_top.get(x, 12)
            if y < ybt:
                # Concave interior shading: left inner wall curves away from top-left light (darker),
                # center-right inner wall curves toward top-left light (warm copper sheen)
                if x in (11, 20):
                    # Repousse vertical fluted rib creases under scallop valleys
                    col = brick[1] if x == 11 else orange[2]
                elif x < 10:
                    col = brick[1] if x < 7 else brick[2]
                elif x < 15:
                    col = orange[2] if y < ybt - 1 else brick[2]
                elif x <= 22:
                    col = orange[4] if (18 <= x <= 20 and y <= ybt - 2) else orange[3]
                else:
                    col = orange[2] if x <= 24 else brick[2]
                put(img, x, y, col)
            else:
                # Open dark belly of the bathing pail
                if y == ybt:
                    put(img, x, y, brick[0] if x < 16 else orange[0])
                elif y == ybt + 1:
                    put(img, x, y, cha[0] if x < 18 else cha[1])
                else:
                    # Deep hollow dark interior with subtle far-right inner curvature hint
                    if 21 <= x <= 24 and y <= yl - 2:
                        put(img, x, y, cha[1])
                    elif x <= 11 or y >= yl - 2:
                        put(img, x, y, darkwood[0])
                    else:
                        put(img, x, y, cha[0])

    # 3. Oval copper exterior front belly & riveted base (below y_lip down to y=28)
    for y in range(14, 29):
        # Smoothly taper oval tub width from x=3..28 at y=14..18 down to x=7..24 at y=28
        if y <= 18:
            xl, xr = 3, 28
        else:
            t = (y - 18) / 10.0
            inset = int(round(3.8 * (t ** 1.35)))
            xl, xr = 3 + inset, 28 - inset

        # Curved oval bottom cutoff at y=27..28
        for x in range(xl, xr + 1):
            if y < y_lip.get(x, 14):
                continue

            nx = (x - 15.5) / 10.2
            bot_y = int(round(26.2 + 2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > bot_y:
                continue

            # Outer silhouette outline in darkest copper ramp shade
            if x == xl or x == xr or y == bot_y:
                put(img, x, y, orange[0] if x < 17 else brick[0])
                continue

            # Riveted bottom foot molding band (1-2 px above bot_y)
            if y == bot_y - 1:
                if x in (9, 13, 18, 22):
                    # Forged copper rivets along base band
                    col = orange[5] if x <= 13 else (orange[4] if x == 18 else orange[2])
                elif x < 13:
                    col = orange[3]
                elif x < 20:
                    col = orange[2]
                else:
                    col = brick[2]
                put(img, x, y, col)
                continue

            if y == bot_y - 2:
                # Subtle seam groove above base ring
                put(img, x, y, orange[1] if x < 16 else brick[1])
                continue

            # Cylindrical hammered copper body shading (top-left light source)
            dimple = ((x * 3 + y * 5) % 7 == 0)
            if x <= 5:
                col = orange[2]
            elif x <= 7:
                col = orange[4] if not dimple else orange[3]
            elif x <= 11:
                # Gleaming vertical copper specular sheen on front-left curve
                col = orange[5] if (8 <= x <= 10 and y <= 24 and not dimple) else orange[4]
            elif x <= 16:
                col = orange[4] if (dimple and x <= 14) else orange[3]
            elif x <= 20:
                col = rooftile[4] if not dimple else orange[2]
            elif x <= 23:
                col = orange[2] if not dimple else brick[3]
            else:
                # Deep shaded right side with faint warm reflected edge at xr - 1
                col = brick[3] if x == xr - 1 else brick[2]
            put(img, x, y, col)

    # 4. Low rolled lip across the front (drawn cleanly over belly transition)
    for x in range(3, 29):
        yl = y_lip[x]
        # Top inner edge outline separating dark belly from bright rolled lip
        if 4 <= x <= 27:
            put(img, x, yl - 1, cha[0] if x < 18 else brick[0])

        # Bright upper roll bead
        if x in (3, 28):
            put(img, x, yl, orange[0] if x == 3 else brick[0])
        elif x <= 14:
            put(img, x, yl, orange[5])
        elif x <= 21:
            put(img, x, yl, orange[4])
        else:
            put(img, x, yl, orange[3])

        # Rounded front face of rolled lip
        if x in (3, 28):
            put(img, x, yl + 1, orange[2] if x == 3 else brick[1])
        elif x <= 13:
            put(img, x, yl + 1, orange[4])
        elif x <= 20:
            put(img, x, yl + 1, orange[3])
        else:
            put(img, x, yl + 1, orange[2])

        # Dark tucked shadow directly underneath the rolled lip overhang
        if 4 <= x <= 27:
            put(img, x, yl + 2, orange[1] if (7 <= x <= 12) else (orange[0] if x < 19 else brick[0]))

    # 5. Small forged copper side carry handles / lugs at left (x=1..2) & right (x=29..30)
    for y, c in [(15, orange[0]), (16, orange[4]), (17, orange[3]), (18, orange[0])]:
        put(img, 2, y, c)
    put(img, 1, 16, orange[0])
    put(img, 1, 17, orange[0])

    for y, c in [(15, brick[0]), (16, orange[2]), (17, brick[2]), (18, brick[0])]:
        put(img, 29, y, c)
    put(img, 30, 16, brick[0])
    put(img, 30, 17, brick[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-buckled-breastplate-bin", (32, 32), draw_buckled_breastplate_bin()),
        ("fa-forge-giant-hex-nuts", (32, 16), draw_giant_hex_nuts()),
        ("fa-forge-copper-bath-pail", (32, 32), draw_copper_bath_pail()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()