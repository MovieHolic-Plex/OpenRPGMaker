import sys
import os
import math
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx if rx > 0 else 999
            dy = (y - cy) / ry if ry > 0 else 999
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def verify_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x},{y})")


def draw_cinnamon_bun_slab():
    """
    32x16 px. Four joined cinnamon buns rest on a low rectangular board,
    with one bun pulled forward to show its dark spiral top and torn cream side.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    CH = PAL["cha"]
    OR = PAL["orange"]
    CR = PAL["cream"]
    WH = PAL["white"]
    INK = PAL["ink"]
    DW = PAL["darkwood"]

    # 1. Soft opaque contact shadow under the low board and forward-pulled bun
    hline(img, 2, 29, 14, INK[0])
    hline(img, 3, 28, 13, INK[1])
    hline(img, 18, 27, 15, INK[0])
    put(img, 1, 13, INK[0])
    put(img, 30, 13, INK[0])

    # 2. Low rectangular wooden board in 3/4 top-down view
    # Top plane of board: y=6..10, Front thickness face: y=11..13
    # Board outline (wood[0])
    hline(img, 2, 29, 6, W[0])
    hline(img, 1, 30, 10, W[0])
    hline(img, 1, 30, 13, W[0])
    vline(img, 1, 7, 13, W[0])
    vline(img, 30, 7, 13, W[0])

    # Board top surface (lit top-left)
    for y in range(7, 10):
        for x in range(2, 30):
            col = C[4] if x < 18 else C[3]
            if y == 7 and x < 24:
                col = C[5]
            put(img, x, y, col)
    # Wood grain details on visible left/right board edges
    put(img, 2, 8, C[5])
    put(img, 3, 9, C[3])
    put(img, 28, 8, C[2])
    put(img, 29, 9, C[2])

    # Board front vertical face (y=11..12)
    hline(img, 2, 29, 10, C[5])  # crisp front rim catchlight
    hline(img, 22, 29, 10, C[3])
    for x in range(2, 30):
        c11 = W[4] if x < 16 else W[3]
        c12 = W[3] if x < 14 else W[2]
        if x > 25:
            c11, c12 = W[2], W[1]
        put(img, x, 11, c11)
        put(img, x, 12, c12)
    # Subtle wood grain & board notch details
    hline(img, 4, 8, 11, W[5])
    hline(img, 11, 15, 12, W[2])

    # Helper to draw a baked bun (top spiral + front crust/icing)
    def draw_joined_bun(x0, x1, y_top, y_bot, is_rightmost=False):
        # Outline top & bottom
        hline(img, x0 + 1, x1 - 1, y_top, CH[0])
        hline(img, x0 + 1, x1 - 1, y_bot, CH[0])
        vline(img, x0, y_top + 1, y_bot - 1, CH[0])
        if is_rightmost:
            vline(img, x1, y_top + 1, y_bot - 1, CH[0])

        # Fill dough body: top plane (y_top+1 .. y_top+4), front face (y_top+5 .. y_bot-1)
        for y in range(y_top + 1, y_bot):
            for x in range(x0 + 1, x1):
                if y <= y_top + 4:
                    # Top plane baked golden brown
                    col = OR[4] if (x - x0) < 4 else CH[6]
                    if y == y_top + 1 and (x - x0) < 4:
                        col = OR[5]
                else:
                    # Front rounded dough face
                    col = CH[5] if (x - x0) < 4 else CH[4]
                    if y == y_bot - 1:
                        col = CH[3]
                put(img, x, y, col)

        # Cinnamon dark spiral on the 3/4 top plane
        cx = (x0 + x1) // 2
        cy = y_top + 2
        put(img, cx, cy, DW[1])
        put(img, cx + 1, cy, DW[2])
        put(img, cx - 1, cy + 1, CH[2])
        put(img, cx, cy + 1, CH[3])
        put(img, cx + 1, cy + 1, DW[2])
        put(img, cx - 1, cy, CH[3])
        put(img, cx + 2, cy + 1, CH[2])

        # Sugar glaze drizzle on top-left shoulder & front drip
        put(img, x0 + 1, y_top + 1, WH[6])
        put(img, x0 + 2, y_top + 1, CR[6])
        put(img, x0 + 1, y_top + 2, CR[5])
        put(img, x0 + 2, y_top + 4, WH[6])
        put(img, x0 + 2, y_top + 5, CR[5])

    # 3. Three joined buns resting in a row on the left/center of the slab (Buns 1, 2, 3)
    # Bun 1: x=3..9, Bun 2: x=9..15, Bun 3: x=15..21, y=1..10
    draw_joined_bun(3, 9, 1, 10, is_rightmost=False)
    draw_joined_bun(9, 15, 1, 10, is_rightmost=False)
    draw_joined_bun(15, 21, 1, 10, is_rightmost=True)

    # Joined crease seams between buns 1-2 and 2-3 (soft baked pinch, not full black split)
    for sx in (9, 15):
        put(img, sx, 1, CH[0])
        vline(img, sx, 2, 5, CH[3])
        vline(img, sx, 6, 8, CH[2])
        put(img, sx, 9, CH[1])
        put(img, sx, 10, CH[0])
        # Extra icing bridging across joined buns
        put(img, sx - 1, 4, CR[6])
        put(img, sx, 4, CR[5])
        put(img, sx + 1, 4, CR[4])

    # Torn inner dough patch on the right side of Bun 3 (x=19..21, y=3..9) where Bun 4 pulled away
    vline(img, 20, 3, 8, CR[4])
    vline(img, 21, 4, 8, CR[2])
    put(img, 20, 4, CR[5])
    put(img, 20, 6, CR[5])
    put(img, 21, 5, CR[3])
    put(img, 21, 9, CR[0])

    # Gap shadow on the wooden board behind pulled-forward Bun 4 (x=22..28, y=7..9)
    rect(img, 22, 7, 27, 8, W[2])
    put(img, 22, 7, W[1])
    put(img, 23, 7, W[1])

    # Stretched/torn pale cream dough tendrils bridging Bun 3 to pulled-forward Bun 4
    put(img, 20, 7, CR[5])
    put(img, 20, 8, CR[3])

    # 4. Bun 4: Pulled forward & slightly right (x=18..28, y=4..14)
    # Overhangs front edge of board slightly, showing torn cream left side + clear dark spiral top
    # Outer silhouette outline
    hline(img, 20, 26, 4, CH[0])
    put(img, 19, 5, CR[0])
    put(img, 27, 5, CH[0])
    vline(img, 18, 6, 12, CR[0])  # Torn cream side outline uses cream[0]
    vline(img, 28, 6, 12, CH[0])  # Baked outer crust uses cha[0]
    put(img, 19, 13, CR[0])
    put(img, 27, 13, CH[0])
    hline(img, 20, 26, 14, CH[0])

    # Fill Bun 4 top plane (y=5..9) - distinct 3/4 oval top (~45% of bun height)
    for y in range(5, 10):
        for x in range(19, 28):
            if (x == 19 or x == 27) and (y == 5):
                continue
            col = OR[4] if x < 24 else CH[6]
            if y == 5 and 20 <= x <= 23:
                col = OR[5]
            if x >= 26:
                col = CH[5]
            put(img, x, y, col)

    # Rich dark cinnamon spiral clearly coiled on Bun 4's top plane
    # Outer to inner coil
    spiral_dark = [
        (21, 6, CH[2]), (22, 6, DW[2]), (23, 6, DW[1]), (24, 6, DW[2]), (25, 6, CH[2]),
        (26, 7, DW[2]), (26, 8, CH[2]),
        (25, 9, CH[2]), (24, 9, DW[2]), (23, 9, DW[2]), (22, 9, CH[3]),
        (21, 8, DW[2]), (21, 7, CH[2]),
        (23, 7, DW[0]), (24, 7, DW[1]), (24, 8, DW[1]), (23, 8, CH[1])
    ]
    for sx, sy, scol in spiral_dark:
        put(img, sx, sy, scol)
    # Golden dough ridge inside the spiral turns
    put(img, 22, 7, OR[5])
    put(img, 22, 8, OR[4])
    put(img, 25, 7, OR[4])
    put(img, 25, 8, CH[6])

    # Fill Bun 4 front crust face (x=22..27, y=10..13)
    for y in range(10, 14):
        for x in range(22, 28):
            if x == 27 and y == 13:
                continue
            col = CH[5] if x < 25 else CH[4]
            if y == 12:
                col = CH[4] if x < 25 else CH[3]
            if y == 13:
                col = CH[2]
            if x == 27:
                col = CH[3] if y < 12 else CH[2]
            put(img, x, y, col)

    # Torn fluffy cream crumb side on left-front of Bun 4 (x=19..22, y=7..13)
    # Jagged fibrous crumb texture with cinnamon ribbon peeking through
    torn_pixels = [
        (19, 6, CR[5]), (20, 6, CR[6]),
        (19, 7, CR[6]), (20, 7, CR[5]), (21, 7, CR[4]),
        (19, 8, CR[5]), (20, 8, CR[6]), (21, 8, CR[5]),
        (19, 9, CR[4]), (20, 9, CH[3]), (21, 9, CR[4]), (22, 9, CR[5]),  # cinnamon ribbon layer
        (19, 10, CR[5]), (20, 10, CR[6]), (21, 10, CR[4]), (22, 10, CR[3]),
        (19, 11, CR[4]), (20, 11, CR[5]), (21, 11, CH[3]), (22, 11, CR[4]),  # lower cinnamon layer
        (19, 12, CR[3]), (20, 12, CR[4]), (21, 12, CR[3]), (22, 12, CR[2]),
        (20, 13, CR[2]), (21, 13, CR[2]),
    ]
    for tx, ty, tcol in torn_pixels:
        put(img, tx, ty, tcol)

    # Melted cream frosting dollop & drip on Bun 4
    put(img, 23, 9, WH[6])
    put(img, 24, 10, WH[6])
    put(img, 24, 11, CR[6])
    put(img, 23, 10, CR[5])

    return img


def draw_pearled_onion_hamper():
    """
    32x32 px. Three large white onions sit above a squat wicker hamper,
    their straw tops braided together into a single thick carrying loop.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    INK = PAL["ink"]
    W = PAL["wood"]
    C = PAL["cedar"]
    CH = PAL["cha"]
    ST = PAL["straw"]
    CR = PAL["cream"]
    WH = PAL["white"]
    KN = PAL["kinari"]

    # 1. Soft opaque contact shadow at bottom (y=28..30)
    fill_ellipse(img, 15.5, 28.8, 12.0, 2.2, INK[0])
    fill_ellipse(img, 15.5, 28.4, 10.5, 1.5, INK[1])

    # 2. Squat wicker hamper body (y=17..29, x=4..27)
    # Tapered squat basket: wider at rolled rim (x=3..28 at y=17..19), slightly tapered base (x=5..26 at y=28)
    for y in range(19, 29):
        t = (y - 19) / 9.0
        x_left = int(round(4 + t * 1.6))
        x_right = int(round(27 - t * 1.6))
        # Subtle bottom curve
        for x in range(x_left, x_right + 1):
            # Curve bottom edge
            dist_center = abs(x - 15.5) / ((x_right - x_left) / 2.0)
            y_curve_limit = 28.8 - 1.2 * (dist_center ** 2)
            if y > y_curve_limit:
                continue

            # Outline check
            is_edge = (x == x_left or x == x_right or (y + 1 > y_curve_limit))
            if is_edge:
                put(img, x, y, W[0])
            else:
                # Wicker weave pattern (checkerboard alternating horizontal ribs & vertical stakes)
                nx = (x - 15.5) / 11.5  # -1.0 (left lit) to +1.0 (right shaded)
                base_shade = 4
                if nx < -0.45:
                    base_shade = 5
                elif nx < 0.15:
                    base_shade = 4
                elif nx < 0.6:
                    base_shade = 3
                else:
                    base_shade = 2

                # Horizontal wicker weave texture
                weave_row = (y - 19) % 2
                weave_col = (x + weave_row * 2) % 4
                if weave_col in (0, 1):
                    shade = min(6, base_shade + 1)
                    col = C[shade]
                elif weave_col == 2:
                    col = C[max(1, base_shade)]
                else:
                    col = W[max(1, base_shade - 1)]

                # Cast shadow directly under the thick rim (y=20)
                if y == 20:
                    col = W[max(1, base_shade - 1)]
                put(img, x, y, col)

    # Braided base foot trim along bottom of hamper
    for x in range(7, 25):
        if (x % 2) == 0:
            put(img, x, 27, W[2] if x > 15 else C[3])

    # 3. Thick rolled wicker rim of the hamper in 3/4 view
    # Back inner rim arc (behind onions, visible at far left/right corners y=15..17)
    for x in range(4, 28):
        put(img, x, 16, W[0])
        put(img, x, 17, W[2])

    # Straw bedding / chaff peeking around onions inside the hamper mouth
    for sx, sy, sc in [
        (5, 16, ST[4]), (6, 17, ST[5]), (4, 17, ST[3]),
        (26, 16, ST[3]), (25, 17, ST[4]), (27, 17, ST[2]),
        (15, 18, ST[3])
    ]:
        put(img, sx, sy, sc)

    # Helper to draw a plump pearled white onion in 3/4 perspective
    def draw_pearled_onion(cx, cy, rx, ry):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Check if on perimeter for dark material outline (white[0])
                    is_outline = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ndx = (x + ox - cx) / rx
                        ndy = (y + oy - cy) / ry
                        if ndx * ndx + ndy * ndy > 1.0:
                            is_outline = True
                            break
                    if is_outline:
                        put(img, x, y, WH[0])
                    else:
                        # Pearled 3D spherical lighting from top-left + papery vertical ribs
                        lx = dx + 0.38
                        ly = dy + 0.42
                        ldist = math.sqrt(lx * lx + ly * ly)
                        if ldist < 0.35:
                            col = WH[6]  # bright pearly sheen
                        elif ldist < 0.68:
                            col = WH[5]
                        elif ldist < 1.0:
                            col = WH[4]
                        elif ldist < 1.32:
                            col = WH[3]
                        else:
                            col = WH[2]

                        # Subtle warm pearlescent tint & papery rib lines
                        angle_rib = round(dx * 5.0)
                        if abs(dx * 5.0 - angle_rib) < 0.14 and dy > -0.4 and ldist >= 0.45:
                            # Subtle vertical contour rib on onion skin
                            if col == WH[5]:
                                col = KN[4]
                            elif col == WH[4]:
                                col = WH[3]
                            elif col == WH[3]:
                                col = WH[2]
                        put(img, x, y, col)

        # Tiny pinched neck crown at top of onion where straw stem emerges
        ncx = int(round(cx))
        ncy = int(round(cy - ry))
        put(img, ncx - 1, ncy, ST[1])
        put(img, ncx, ncy, CR[4])
        put(img, ncx + 1, ncy, ST[0])

    # 4. Three large white onions nestled in the hamper
    # Back-center onion (slightly higher, tucked behind front two): center (15.5, 13.5)
    draw_pearled_onion(15.5, 13.2, 5.2, 4.4)
    # Front-left onion: center (10.2, 16.0)
    draw_pearled_onion(10.2, 16.0, 5.6, 4.7)
    # Front-right onion: center (21.0, 16.0)
    draw_pearled_onion(21.0, 16.0, 5.6, 4.7)

    # Re-draw the front rolled wicker rim OVER the bottom of the onions so they sit *inside* the hamper
    # Front rim curves gently downwards in 3/4 view from y=17 at sides to y=19..20 in center
    for x in range(3, 29):
        dx = (x - 15.5) / 12.5
        rim_y = int(round(19.3 - 1.5 * (dx * dx)))
        # Top outline of front rim
        put(img, x, rim_y - 1, W[0])
        # Rolled wicker segments (diagonal twist pattern)
        nx = dx
        twist = (x // 2) % 2
        if nx < -0.35:
            c_top = C[6] if twist == 0 else C[5]
            c_bot = C[4]
        elif nx < 0.35:
            c_top = C[5] if twist == 0 else C[4]
            c_bot = C[3]
        else:
            c_top = C[4] if twist == 0 else C[3]
            c_bot = W[3]
        put(img, x, rim_y, c_top)
        put(img, x, rim_y + 1, c_bot)
        # Bottom dark groove under rolled rim
        put(img, x, rim_y + 2, W[0] if (x == 3 or x == 28) else W[1])

    # Rim outer cap pixels at x=3 and x=28
    vline(img, 3, 17, 19, W[0])
    vline(img, 28, 17, 19, W[0])

    # Small side ear handles on wicker hamper (x=2..3 and x=28..29 at y=20..23)
    for hy in range(20, 24):
        put(img, 2, hy, W[0])
        put(img, 3, hy, C[4] if hy < 22 else W[3])
        put(img, 29, hy, W[0])
        put(img, 28, hy, W[2] if hy > 21 else C[2])

    # 5. Dried straw tops of all three onions converging & braided into a single thick carrying loop
    # First, draw the three straw stalks gathering from each onion crown toward a central knot at (15..16, 8..9)
    # Left onion crown ~(10, 11) -> knot (14..15, 8..9)
    left_stalk = [
        (9, 11, ST[0]), (10, 11, ST[4]), (11, 11, ST[3]), (12, 11, ST[0]),
        (10, 10, ST[0]), (11, 10, ST[5]), (12, 10, ST[3]), (13, 10, ST[0]),
        (11, 9, ST[0]), (12, 9, ST[4]), (13, 9, ST[3]), (14, 9, ST[1]),
    ]
    # Right onion crown ~(21, 11) -> knot (16..17, 8..9)
    right_stalk = [
        (19, 11, ST[0]), (20, 11, ST[3]), (21, 11, ST[2]), (22, 11, ST[0]),
        (18, 10, ST[0]), (19, 10, ST[4]), (20, 10, ST[2]), (21, 10, ST[0]),
        (17, 9, ST[1]), (18, 9, ST[3]), (19, 9, ST[2]), (20, 9, ST[0]),
    ]
    # Center onion crown ~(15..16, 9..10)
    center_stalk = [
        (14, 10, ST[2]), (15, 10, ST[4]), (16, 10, ST[3]), (17, 10, ST[1]),
        (14, 9, ST[3]), (15, 9, ST[5]), (16, 9, ST[3]),
    ]
    for px_list in (left_stalk, right_stalk, center_stalk):
        for sx, sy, sc in px_list:
            put(img, sx, sy, sc)

    # Single thick braided carrying loop arching at the top (y=1..8, x=10..21)
    # Outer ring radius ~5.5x, 4.0y; inner hole clear transparent pixels at x=14..17, y=4..6
    loop_cx, loop_cy = 15.5, 5.2
    for y in range(1, 10):
        for x in range(10, 22):
            dx = (x - loop_cx) / 5.4
            dy = (y - loop_cy) / 4.2
            r_out = dx * dx + dy * dy

            idx = (x - loop_cx) / 2.2
            idy = (y - (loop_cy + 0.2)) / 1.65
            r_in = idx * idx + idy * idy

            if r_out <= 1.0 and r_in >= 1.0:
                # Check outline
                is_out = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    odx = (x + ox - loop_cx) / 5.4
                    ody = (y + oy - loop_cy) / 4.2
                    oidx = (x + ox - loop_cx) / 2.2
                    oidy = (y + oy - (loop_cy + 0.2)) / 1.65
                    if odx * odx + ody * ody > 1.0 or oidx * oidx + oidy * oidy < 1.0:
                        is_out = True
                        break
                if is_out:
                    # Keep convergence bottom blended cleanly into stalks
                    if y >= 8 and 13 <= x <= 18:
                        put(img, x, y, ST[2] if (x + y) % 2 == 0 else ST[3])
                    else:
                        put(img, x, y, ST[0])
                else:
                    # Alternating braid plait shading (top-left lit)
                    braid_phase = (x + y) % 3
                    is_lit = (x <= 16 and y <= 5)
                    if braid_phase == 0:
                        col = ST[5] if is_lit else ST[4]
                    elif braid_phase == 1:
                        col = ST[4] if is_lit else ST[3]
                    else:
                        col = ST[2] if is_lit else ST[1]
                    put(img, x, y, col)

    # Central binding collar / braided knot where all 3 stalks join into the carrying loop (x=13..18, y=7..9)
    hline(img, 13, 18, 8, ST[0])
    put(img, 13, 8, ST[0])
    put(img, 14, 8, ST[5])
    put(img, 15, 8, ST[4])
    put(img, 16, 8, ST[5])
    put(img, 17, 8, ST[3])
    put(img, 18, 8, ST[0])
    # Wispy straw tips sticking out from the binding knot
    put(img, 11, 7, ST[0])
    put(img, 12, 7, ST[4])
    put(img, 19, 7, ST[3])
    put(img, 20, 7, ST[0])

    return img


def draw_market_twin_pitcher():
    """
    32x32 px. Two cobalt clay pitchers share a broad central loop handle,
    with their mouths tilted outward and their flat bellies joined above a single foot.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    INK = PAL["ink"]
    BL = PAL["blue"]
    NV = PAL["navy"]
    GL = PAL["glass"]
    CR = PAL["cream"]
    ST = PAL["straw"]
    CH = PAL["cha"]

    # 1. Soft opaque contact shadow under the single shared ceramic foot
    fill_ellipse(img, 15.5, 29.0, 9.5, 2.0, INK[0])
    fill_ellipse(img, 15.5, 28.6, 7.8, 1.4, INK[1])

    # 2. Broad central loop handle (drawn partially first for back arch, or integrated cleanly)
    # The broad loop handle arches up in the center between the two pitchers (x=11..20, y=2..14),
    # rooting into the central bridge where the two pitchers join (y=13..16).
    h_cx, h_cy = 15.5, 8.5
    for y in range(2, 16):
        for x in range(10, 22):
            dx = (x - h_cx) / 5.2
            dy = (y - h_cy) / 6.5
            r_out = dx * dx + dy * dy

            idx = (x - h_cx) / 2.2
            idy = (y - (h_cy + 0.5)) / 3.4
            r_in = idx * idx + idy * idy

            if r_out <= 1.0 and r_in >= 1.0:
                is_out = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    odx = (x + ox - h_cx) / 5.2
                    ody = (y + oy - h_cy) / 6.5
                    oidx = (x + ox - h_cx) / 2.2
                    oidy = (y + oy - (h_cy + 0.5)) / 3.4
                    if odx * odx + ody * ody > 1.0 or oidx * oidx + oidy * oidy < 1.0:
                        is_out = True
                        break
                if is_out:
                    put(img, x, y, BL[0])
                else:
                    # Broad strap handle with central ridge highlight
                    if y <= 5:
                        col = BL[5] if x <= 16 else BL[4]
                    elif x < 14:
                        col = BL[4]
                    elif x <= 17:
                        col = BL[3]
                    else:
                        col = BL[2]
                    # Specular glaze highlight on top-left curve of broad loop handle
                    if (x in (13, 14, 15) and y == 3) or (x == 12 and y == 4):
                        col = GL[6]
                    put(img, x, y, col)

    # 3. Single shared flared clay foot at bottom (x=8..23, y=25..29)
    # Foot has warm unglazed/terracotta-cream rim edge + cobalt glazed upper moulding
    for y in range(25, 30):
        rx = 6.2 + (y - 25) * 0.45
        if y == 29:
            rx = 6.8
        for x in range(7, 25):
            dx = (x - 15.5) / rx
            # Curve front edge of oval foot in 3/4 view
            y_front = 28.3 + 0.9 * (1.0 - dx * dx) if abs(dx) <= 1.0 else 24.0
            if abs(dx) <= 1.0 and y <= y_front:
                is_edge = (abs(x - 1 - 15.5) / rx > 1.0) or (abs(x + 1 - 15.5) / rx > 1.0) or (y + 1 > y_front)
                if is_edge:
                    put(img, x, y, BL[0] if y < 28 else CH[0])
                else:
                    if y >= 28:
                        # Unglazed stoneware clay foot ring at very bottom
                        col = CR[4] if dx < -0.2 else (CR[3] if dx < 0.35 else CR[2])
                    elif y == 26:
                        # Cobalt molding collar
                        col = BL[4] if dx < -0.25 else (BL[3] if dx < 0.3 else BL[1])
                    else:
                        col = BL[3] if dx < -0.2 else (BL[2] if dx < 0.3 else NV[1])
                    put(img, x, y, col)

    # 4. Joined Twin Flat-Bellied Cobalt Pitchers + Outward-Tilted Necks
    # Left belly center ~(9.5, 19.5), Right belly center ~(21.5, 19.5), joined seamlessly across x=13..18
    # Flat-bellied flask-like front faces (wide oval front, clear shoulder top plane, central seam groove)
    body_mask = {}
    for y in range(9, 27):
        for x in range(2, 30):
            in_vessel = False
            side = None

            # Left pitcher lower joined belly + outward-tilted neck
            if y >= 14:
                # Squat wide flat-fronted belly
                bx = (x - 9.8) / 6.8
                by = (y - 19.8) / 6.2
                if bx * bx + by * by <= 1.0:
                    in_vessel = True
                    side = "L"
            if 9 <= y <= 16:
                # Neck tilting outward-left from (9.2, 15) up to mouth center (6.2, 9.5)
                t = (16.0 - y) / 7.0
                ncx = 9.4 - t * 3.2
                nrx = 3.5 - 0.3 * math.sin(t * math.pi)
                if abs(x - ncx) <= nrx:
                    in_vessel = True
                    side = "L"

            # Right pitcher lower joined belly + outward-tilted neck
            if y >= 14:
                bx = (x - 21.2) / 6.8
                by = (y - 19.8) / 6.2
                if bx * bx + by * by <= 1.0:
                    if in_vessel:
                        side = "MID"
                    else:
                        in_vessel = True
                        side = "R"
            if 9 <= y <= 16:
                # Neck tilting outward-right from (21.6, 15) up to mouth center (24.8, 9.5)
                t = (16.0 - y) / 7.0
                ncx = 21.6 + t * 3.2
                nrx = 3.5 - 0.3 * math.sin(t * math.pi)
                if abs(x - ncx) <= nrx:
                    in_vessel = True
                    side = "R"

            # Central bridge joining the two flat bellies cleanly (x=12..19, y=15..25)
            if 15 <= y <= 25 and 12 <= x <= 19:
                # Smooth saddle between shoulders at y=15 and shared waist above foot at y=25
                in_vessel = True
                if side is None:
                    side = "MID"

            if in_vessel:
                body_mask[(x, y)] = side

    # Render pitcher bodies from mask with cobalt clay shading & material outline
    for (x, y), side in body_mask.items():
        # Outline test
        is_outline = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in body_mask:
                is_outline = True
                break

        if is_outline:
            # Blend bottom smoothly into foot collar
            if y == 26 and 9 <= x <= 22:
                put(img, x, y, NV[1])
            else:
                put(img, x, y, BL[0])
            continue

        # Shading for left flat belly, central join crease, and right flat belly
        if x <= 15:
            # Left pitcher local coordinates
            lx = (x - 8.5) / 6.0
            ly = (y - 18.5) / 6.5
            # Top shoulder plane (y=14..17) catches strong top-left light
            if y <= 16:
                col = BL[5] if x <= 8 else BL[4]
            else:
                # Flat belly front face with crisp ceramic glaze falloff
                if lx < -0.35 and ly < 0.25:
                    col = BL[5]
                elif lx < 0.25 and ly < 0.45:
                    col = BL[4]
                elif lx < 0.65 and ly < 0.7:
                    col = BL[3]
                else:
                    col = BL[2]
        else:
            # Right pitcher local coordinates
            rx_loc = (x - 21.5) / 6.0
            ry_loc = (y - 18.5) / 6.5
            if y <= 16:
                col = BL[4] if x <= 22 else BL[3]
            else:
                if rx_loc < -0.25 and ry_loc < 0.15:
                    col = BL[4]
                elif rx_loc < 0.25 and ry_loc < 0.45:
                    col = BL[3]
                elif rx_loc < 0.6 and ry_loc < 0.7:
                    col = BL[2]
                else:
                    col = BL[1]

        # Vertical joined valley seam between the two flat bellies (x=15..16, y=16..24)
        if x == 15 and 16 <= y <= 24:
            col = BL[2] if y < 20 else BL[1]
        elif x == 16 and 16 <= y <= 24:
            col = NV[1] if y > 18 else BL[2]

        put(img, x, y, col)

    # Painted cream/white slip folk-market bands & medallion motifs on the two flat bellies
    # Left belly flat face motif (centered around x=9, y=20)
    for mx, my, mc in [
        (6, 19, CR[5]), (7, 19, CR[6]), (8, 19, CR[6]), (9, 19, CR[5]), (10, 19, CR[4]), (11, 19, CR[3]),
        (7, 21, BL[5]), (8, 21, CR[5]), (9, 20, CR[5]), (9, 21, CR[4]), (10, 21, BL[4]),
    ]:
        if (mx, my) in body_mask:
            put(img, mx, my, mc)

    # Right belly flat face motif (centered around x=22, y=20, slightly darker in right-side shade)
    for mx, my, mc in [
        (20, 19, CR[4]), (21, 19, CR[5]), (22, 19, CR[4]), (23, 19, CR[3]), (24, 19, CR[2]), (25, 19, CR[2]),
        (21, 21, BL[4]), (22, 20, CR[4]), (22, 21, CR[3]), (23, 21, CR[2]), (24, 21, BL[3]),
    ]:
        if (mx, my) in body_mask:
            put(img, mx, my, mc)

    # Glossy cobalt ceramic specular highlights on shoulders & necks
    for gx, gy in [(6, 16), (7, 16), (6, 17), (5, 12), (6, 13), (19, 16), (20, 17)]:
        put(img, gx, gy, GL[6] if gx < 15 else BL[5])

    # Re-anchor the front roots of the central loop handle onto the upper shoulders (x=11..13 & 18..20, y=13..15)
    put(img, 12, 14, BL[4])
    put(img, 13, 15, BL[3])
    put(img, 19, 14, BL[3])
    put(img, 18, 15, BL[2])
    # Clean outline around the inner keyhole window of the central loop handle
    for y in range(5, 15):
        for x in range(13, 19):
            idx = (x - h_cx) / 2.2
            idy = (y - (h_cy + 0.5)) / 3.4
            if idx * idx + idy * idy < 0.85:
                img.putpixel((x, y), (0, 0, 0, 0))
    # Ensure dark outline around inner hole of handle
    for y in range(5, 15):
        for x in range(12, 20):
            if img.getpixel((x, y))[3] == 255:
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx_p, ny_p = x + ox, y + oy
                    if 13 <= nx_p <= 18 and 5 <= ny_p <= 14 and img.getpixel((nx_p, ny_p))[3] == 0:
                        put(img, x, y, BL[0])
                        break

    # 5. Outward-tilted 3/4 pitcher mouths & pouring spouts (clearly showing dark interior openings!)
    # Left mouth tilted outward-left: centered at (5.8, 8.8), spout pinch at far left (x=1..2, y=8..9)
    def draw_tilted_mouth(cx, cy, tilt_dir):
        # tilt_dir: -1 for left pitcher (tilted left), +1 for right pitcher (tilted right)
        rx, ry = 4.2, 2.3
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 5), int(cx + 6)):
                # Rotate ellipse slightly outward to show outward tilt
                ang = tilt_dir * 0.28
                dx_raw = x - cx
                dy_raw = y - cy
                # Pinch pouring lip on outer tip
                if tilt_dir == -1 and dx_raw < -2.5:
                    ry_eff = ry * 0.75
                elif tilt_dir == 1 and dx_raw > 2.5:
                    ry_eff = ry * 0.75
                else:
                    ry_eff = ry

                rx_rot = (dx_raw * math.cos(ang) + dy_raw * math.sin(ang)) / rx
                ry_rot = (-dx_raw * math.sin(ang) + dy_raw * math.cos(ang)) / ry_eff
                d2 = rx_rot * rx_rot + ry_rot * ry_rot

                if d2 <= 1.0:
                    # Check outer rim outline
                    is_out = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        dx2 = x + ox - cx
                        dy2 = y + oy - cy
                        ry_e2 = ry * 0.75 if (tilt_dir == -1 and dx2 < -2.5) or (tilt_dir == 1 and dx2 > 2.5) else ry
                        rx2 = (dx2 * math.cos(ang) + dy2 * math.sin(ang)) / rx
                        ry2 = (-dx2 * math.sin(ang) + dy2 * math.cos(ang)) / ry_e2
                        if rx2 * rx2 + ry2 * ry2 > 1.0:
                            is_out = True
                            break

                    if is_out:
                        put(img, x, y, BL[0])
                    elif d2 <= 0.42:
                        # Deep dark hollow interior of pitcher mouth
                        put(img, x, y, NV[0] if rx_rot < 0 else NV[1])
                    else:
                        # Thick glazed clay lip rim in 3/4 view (front lip brighter, inner back lip shaded)
                        if dy_raw >= 0:
                            col = BL[5] if (tilt_dir == -1 or dx_raw < 0) else BL[4]
                        else:
                            col = BL[3] if dx_raw > 0 else BL[4]
                        put(img, x, y, col)

        # Pouring spout tip highlight & crisp lip definition
        if tilt_dir == -1:
            put(img, 1, 8, BL[0])
            put(img, 2, 8, BL[5])
            put(img, 3, 9, GL[6])
            put(img, 5, 10, GL[6])
        else:
            put(img, 30, 8, BL[0])
            put(img, 29, 8, BL[4])
            put(img, 27, 10, BL[5])
            put(img, 25, 10, BL[5])

    draw_tilted_mouth(5.6, 8.8, -1)
    draw_tilted_mouth(25.4, 8.8, 1)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cinnamon-bun-slab", (32, 16), draw_cinnamon_bun_slab),
        ("fa-pearled-onion-hamper", (32, 32), draw_pearled_onion_hamper),
        ("fa-market-twin-pitcher", (32, 32), draw_market_twin_pitcher),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()