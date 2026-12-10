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


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def validate_image(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in locked palette"
                )


def draw_bark_dipper_bin() -> Image.Image:
    """
    fa-camp-bark-dipper-bin (32x32):
    A folded sheet of white birch bark makes a wide boat-shaped water carrier
    with pinched upright ends, a blue water surface and dark cross-stitches down
    the near seam. Strict 3/4 top-down perspective.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    W = PAL["white"]      # 0..6: birch outer bark ramp
    K = PAL["kinari"]     # 0..5: warm birch underside / shaded bark
    C = PAL["cedar"]      # 0..6: golden-tan inner bark lining
    WD = PAL["wood"]      # 0..6: spruce-root stitching & pinched pegs
    DW = PAL["darkwood"]  # 0..5: deepest bark lenticels & stitch holes
    GL = PAL["glass"]     # 0..6: clear blue water ramp
    BL = PAL["blue"]      # 0..5: rich blue water midtones
    SH = PAL["asphalt"]   # 0..5: ground contact shadow

    # 1. Ground contact shadow under boat base (y=26..29)
    shadow_spans = {
        26: (5, 27, SH[1]),
        27: (4, 28, SH[0]),
        28: (6, 26, SH[0]),
        29: (9, 23, SH[1]),
    }
    for y, (x0, x1, col) in shadow_spans.items():
        hline(img, x0, x1, y, col)
    hline(img, 8, 24, 28, DW[0])

    # 2. Boat-shaped carrier hull & open top basin
    # Far rim & inner birch-bark wall (y=7..14)
    back_rim = {
        7: (9, 22),
        8: (7, 24),
        9: (5, 26),
        10: (4, 27),
    }
    for y, (x0, x1) in back_rim.items():
        hline(img, x0, x1, y, C[1] if y == 7 else C[3])
    # Top edge outline of far rim
    hline(img, 9, 22, 6, K[0])
    put(img, 7, 7, K[0])
    put(img, 8, 7, K[0])
    put(img, 23, 7, K[0])
    put(img, 24, 7, K[0])
    put(img, 5, 8, K[0])
    put(img, 6, 8, K[0])
    put(img, 25, 8, K[0])
    put(img, 26, 8, K[0])

    # Highlight along far birch rim lip (top-left lit)
    hline(img, 9, 18, 7, W[6])
    hline(img, 19, 22, 7, W[5])
    put(img, 7, 8, W[6])
    put(img, 8, 8, W[6])
    put(img, 23, 8, W[4])
    put(img, 24, 8, W[4])

    # Inner tan bark wall visible above water line (y=8..10)
    hline(img, 9, 17, 8, C[4])
    hline(img, 18, 22, 8, C[5])
    hline(img, 7, 15, 9, C[3])
    hline(img, 16, 24, 9, C[4])

    # 3. Pinched upright ends (left prow x=1..6, y=3..21; right stern x=25..30, y=3..21)
    # Left pinched upright prow (brighter, top-left light)
    left_pinch = [
        (3, 2, 3),
        (4, 2, 4),
        (5, 1, 5),
        (6, 1, 6),
        (7, 1, 6),
        (8, 1, 6),
        (9, 2, 6),
        (10, 2, 6),
        (11, 2, 6),
        (12, 2, 6),
        (13, 2, 6),
        (14, 3, 6),
        (15, 3, 7),
        (16, 3, 7),
        (17, 4, 8),
        (18, 4, 8),
        (19, 5, 8),
    ]
    for y, x0, x1 in left_pinch:
        for x in range(x0, x1 + 1):
            if x == x0 or y == 3:
                put(img, x, y, W[0])
            elif x == x0 + 1:
                put(img, x, y, W[6] if y < 13 else W[5])
            elif x == x1:
                put(img, x, y, C[2] if y < 12 else W[2])
            else:
                put(img, x, y, W[5] if y < 14 else W[4])
    # Fold crease & wooden tie/clamp on left pinched upright end
    vline(img, 4, 4, 13, K[1])
    vline(img, 3, 5, 12, W[6])
    # Spruce-root wrap clamping the left upright pinch
    hline(img, 2, 5, 7, WD[1])
    hline(img, 2, 5, 8, WD[3])
    put(img, 3, 8, WD[5])

    # Right pinched upright end (shaded right side)
    right_pinch = [
        (3, 28, 29),
        (4, 27, 29),
        (5, 26, 30),
        (6, 25, 30),
        (7, 25, 30),
        (8, 25, 30),
        (9, 25, 29),
        (10, 25, 29),
        (11, 25, 29),
        (12, 25, 29),
        (13, 25, 29),
        (14, 25, 28),
        (15, 24, 28),
        (16, 24, 28),
        (17, 23, 27),
        (18, 23, 27),
        (19, 23, 26),
    ]
    for y, x0, x1 in right_pinch:
        for x in range(x0, x1 + 1):
            if x == x1 or y == 3:
                put(img, x, y, W[0])
            elif x == x0:
                put(img, x, y, C[3] if y < 12 else W[3])
            elif x == x1 - 1:
                put(img, x, y, W[2])
            else:
                put(img, x, y, W[4] if y < 11 else W[3])
    # Fold crease & binding on right pinched upright end
    vline(img, 27, 4, 13, K[1])
    vline(img, 26, 5, 11, W[5])
    hline(img, 26, 29, 7, WD[0])
    hline(img, 26, 29, 8, WD[2])
    put(img, 27, 8, WD[4])

    # 4. Wide blue water surface inside the boat basin (y=9..16, ~30% of sprite height)
    water_spans = {
        9: (8, 23),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (6, 25),
        14: (7, 24),
        15: (9, 22),
        16: (11, 20),
    }
    for y, (x0, x1) in water_spans.items():
        for x in range(x0, x1 + 1):
            # Shaded near far-left inner wall, brighter toward front-right reflection
            if y == 9:
                col = GL[2] if x < 16 else GL[3]
            elif y in (10, 11):
                col = BL[2] if x < 11 else (GL[4] if x < 21 else GL[3])
            elif y in (12, 13):
                col = GL[3] if x < 9 else (GL[4] if x < 22 else BL[2])
            elif y == 14:
                col = GL[4] if x < 18 else GL[3]
            else:
                col = GL[5] if x < 17 else GL[4]
            put(img, x, y, col)

    # Crisp water surface ripples & bright highlights
    hline(img, 10, 15, 11, GL[5])
    hline(img, 11, 13, 11, GL[6])
    hline(img, 17, 21, 12, GL[5])
    put(img, 19, 12, GL[6])
    hline(img, 9, 13, 13, GL[5])
    hline(img, 14, 18, 14, GL[6])
    # Subtle water meniscus dark edge against inner bark wall
    hline(img, 8, 23, 9, GL[1])
    put(img, 6, 10, GL[1])
    put(img, 25, 10, GL[1])

    # 5. Front birch-bark belly & folded outer hull (y=14..27)
    hull_spans = {
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (8, 23),
        26: (10, 21),
        27: (12, 19),
    }

    # Near rim curve separating water from front birch face
    near_rim_y = {}
    for x in range(4, 28):
        dx = (x - 15.5) / 11.5
        ry = int(round(16.8 - 2.8 * (dx * dx)))
        near_rim_y[x] = ry

    for y, (x0, x1) in hull_spans.items():
        for x in range(x0, x1 + 1):
            if y < near_rim_y.get(x, 14):
                continue
            # Outline check (bottom/left/right hull boundary)
            is_left_edge = x == x0
            is_right_edge = x == x1
            next_span = hull_spans.get(y + 1)
            is_bottom_edge = (next_span is None) or (x < next_span[0] or x > next_span[1])

            if is_bottom_edge:
                col = K[0] if x < 16 else W[0]
            elif is_left_edge:
                col = W[0]
            elif is_right_edge:
                col = W[0]
            elif y == near_rim_y[x]:
                # Thick folded birch rim lip (bright on left/center, shaded right)
                col = W[6] if x < 19 else (W[5] if x < 24 else W[4])
            elif y == near_rim_y[x] + 1:
                col = C[5] if x < 17 else C[4]  # warm inner bark edge peeking under rim
            else:
                # 3D curved cylinder shading of white birch bark sheet
                nx = (x - 15.5) / 12.0
                ny = (y - 16.0) / 11.0
                shade = -0.55 * nx - 0.55 * ny
                if shade > 0.12:
                    col = W[6]
                elif shade > -0.15:
                    col = W[5]
                elif shade > -0.40:
                    col = W[4]
                elif shade > -0.62:
                    col = W[3]
                else:
                    col = W[2]
            put(img, x, y, col)

    # Diagonal overlap flap line where the birch sheet folds from the left/right corners toward center seam
    for step in range(6):
        put(img, 6 + step, 17 + step, K[1])
        put(img, 25 - step, 17 + step, W[1])

    # Characteristic horizontal birch-bark lenticel dashes on white outer surface
    lenticels = [
        (7, 19, 8, K[1]),
        (9, 21, 11, K[0]),
        (8, 23, 9, K[1]),
        (11, 19, 12, K[2]),
        (20, 19, 22, W[1]),
        (21, 21, 23, K[0]),
        (19, 23, 21, W[1]),
        (12, 24, 13, K[1]),
        (18, 25, 19, W[1]),
    ]
    for x0, y, x1, col in lenticels:
        hline(img, x0, x1, y, col)

    # 6. Prominent folded near seam & dark spruce-root cross-stitches down the front face
    # Slight overlap ridge at x=15..16 from rim (y=17) down to keel (y=26)
    for y in range(17, 27):
        put(img, 15, y, K[2])
        put(img, 16, y, W[2])

    # Three crisp dark cross-stitches ('X' lacing) down the near vertical seam (y=18..25)
    # Cross-stitch 1: y=18..19
    put(img, 14, 18, DW[1])
    put(img, 17, 18, DW[1])
    put(img, 15, 18, WD[2])
    put(img, 16, 19, WD[2])
    put(img, 16, 18, DW[2])
    put(img, 15, 19, DW[2])
    put(img, 14, 19, DW[1])
    put(img, 17, 19, DW[1])

    # Cross-stitch 2: y=21..22
    put(img, 14, 21, DW[1])
    put(img, 17, 21, DW[1])
    put(img, 15, 21, WD[2])
    put(img, 16, 22, WD[2])
    put(img, 16, 21, DW[2])
    put(img, 15, 22, DW[2])
    put(img, 14, 22, DW[1])
    put(img, 17, 22, DW[1])

    # Cross-stitch 3: y=24..25
    put(img, 14, 24, DW[0])
    put(img, 17, 24, DW[0])
    put(img, 15, 24, WD[1])
    put(img, 16, 25, WD[1])
    put(img, 16, 24, DW[1])
    put(img, 15, 25, DW[1])
    put(img, 14, 25, DW[0])
    put(img, 17, 25, DW[0])

    return img


def draw_pancake_slab() -> Image.Image:
    """
    fa-camp-pancake-slab (32x16):
    Three thick golden pancakes overlap on a chipped charcoal-gray slab,
    with one pale curled edge overhanging the front. Strict 3/4 top-down view.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    KU = PAL["kuro"]       # 0..7: charcoal-gray slate slab ramp
    AS = PAL["asphalt"]    # 0..5: slab crevices & contact shadow
    IB = PAL["ibushi"]     # 0..7: chipped stone facets
    OR = PAL["orange"]     # 0..5: browned golden pancake top
    YL = PAL["yellow"]     # 0..5: warm golden highlights
    CR = PAL["cream"]      # 0..6: pale fluffy pancake edge & curled overhang
    FW = PAL["floorwood"]  # 0..5: rich toasted griddle sear

    # 1. Soft opaque contact shadow underneath the stone slab (y=13..15)
    hline(img, 3, 29, 14, KU[0])
    hline(img, 6, 26, 15, AS[0])
    put(img, 2, 13, KU[0])
    put(img, 30, 13, KU[0])

    # 2. Chipped charcoal-gray stone slab in 3/4 top-down view
    # Top plane: y=4..10, Front rock thickness face: y=11..13 (with chips on corners & front edge)
    slab_top_spans = {
        4: (5, 26),
        5: (3, 28),
        6: (2, 29),
        7: (1, 30),
        8: (1, 30),
        9: (2, 30),
        10: (3, 29),
    }
    for y, (x0, x1) in slab_top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 4 or x == x0:
                col = KU[1] if y == 4 else KU[2]
            elif x == x1:
                col = KU[0]
            else:
                # Top-left lit charcoal slate surface
                if x + y < 18:
                    col = KU[4]
                elif x < 23 and y < 9:
                    col = KU[3]
                else:
                    col = AS[2]
            put(img, x, y, col)

    # Slab top bevel highlight (top-left edge) & chipped notches
    hline(img, 6, 16, 4, KU[5])
    put(img, 4, 5, KU[5])
    put(img, 3, 6, KU[5])
    # Deliberate chipped notches along left, back-right, and front-right stone edge
    put(img, 20, 4, (0, 0, 0, 0))
    put(img, 20, 5, IB[4])  # bright freshly chipped facet
    put(img, 21, 5, KU[2])
    put(img, 1, 8, (0, 0, 0, 0))
    put(img, 2, 8, IB[4])
    put(img, 30, 8, (0, 0, 0, 0))
    put(img, 29, 8, KU[1])

    # Slab front vertical face (y=11..13) showing rough quarried thickness & chips
    front_spans = {
        11: (2, 29),
        12: (3, 28),
        13: (5, 27),
    }
    for y, (x0, x1) in front_spans.items():
        for x in range(x0, x1 + 1):
            if y == 13 or x == x0 or x == x1:
                col = KU[0]
            elif y == 11:
                col = IB[3] if x < 12 else (KU[2] if x < 23 else KU[1])
            else:
                col = KU[2] if x < 10 else KU[1]
            put(img, x, y, col)

    # Chipped fracture facets on front stone edge (left and right of overhanging pancake)
    put(img, 7, 11, IB[5])
    put(img, 8, 11, IB[4])
    put(img, 8, 12, KU[2])
    put(img, 24, 11, KU[1])
    put(img, 25, 11, IB[4])
    put(img, 25, 12, KU[0])
    put(img, 26, 13, (0, 0, 0, 0))  # chip cutout on bottom-right slab edge

    # Helper to draw one thick 3/4 pancake (golden-brown top + pale fluffy rim + thick cakey side)
    def draw_pancake(cx: float, cy: float, rx: float, ry: float, browned_shift: int = 0) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(31, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(15, int(math.ceil(cy + ry + 3)))

        # Cast subtle dark contact shadow onto slab/pancake underneath (1px below & right)
        for y in range(y_min + 2, y_max + 1):
            for x in range(x_min + 1, x_max + 1):
                dx = (x - 0.5 - cx) / rx
                dy = (y - 1.6 - cy) / ry
                if dx * dx + dy * dy <= 1.02:
                    cur = img.getpixel((x, y))
                    if cur[3] == 255:
                        put(img, x, y, FW[0])

        # Thick cakey front edge (2px thickness below top plane)
        for y in range(y_min + 1, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy1 = (y - 1.0 - cy) / ry
                dy2 = (y - 1.9 - cy) / ry
                if dx * dx + dy1 * dy1 <= 1.0 or dx * dx + dy2 * dy2 <= 1.0:
                    if dx * dx + ((y - cy) / ry) ** 2 > 0.92:
                        if dx * dx + dy2 * dy2 > 0.84 or y >= int(round(cy + ry + 1)):
                            col = FW[0]  # dark toasted bottom outline of pancake
                        elif x < cx:
                            col = CR[5]  # pale fluffy cooked batter side (lit left)
                        elif x < cx + rx * 0.45:
                            col = CR[4]
                        else:
                            col = CR[3]  # shaded pale cakey side
                        put(img, x, y, col)

        # Golden griddle-browned top plane with pale outer batter ring
        for y in range(y_min, y_max):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 > 0.82:
                        # Outer outline on top-back/sides, pale batter ring on inner rim
                        if dy < -0.25 or dx < -0.75 or dx > 0.78:
                            col = FW[1] if (dx < 0 and dy < 0) else FW[0]
                        else:
                            col = CR[6] if dx < 0.1 else CR[5]
                    elif d2 > 0.60:
                        # Pale golden transition ring around browned center
                        col = YL[5] if (dx + dy < -0.1) else (CR[5] if dy > 0.35 else YL[4])
                    else:
                        # Rich golden-brown cooked center
                        light = -dx * 0.6 - dy * 0.7
                        if light > 0.25:
                            col = OR[4] if browned_shift == 0 else YL[4]
                        elif light > -0.18:
                            col = OR[3]
                        else:
                            col = OR[2] if browned_shift >= 0 else FW[3]
                    put(img, x, y, col)

    # 3. Three overlapping thick golden pancakes (back-left, right, and front-center overhanging)
    # Pancake 1 (left-back on slab)
    draw_pancake(cx=9.5, cy=5.5, rx=5.6, ry=2.9, browned_shift=0)
    # Tiny griddle bubble dots on pancake 1
    put(img, 8, 5, FW[2])
    put(img, 10, 4, YL[5])

    # Pancake 2 (right-middle overlapping pancake 1)
    draw_pancake(cx=21.2, cy=6.0, rx=5.8, ry=3.0, browned_shift=-1)
    put(img, 20, 5, OR[4])
    put(img, 22, 6, FW[2])
    put(img, 19, 6, FW[2])

    # Pancake 3 (front-center overlapping both, sitting near front edge of slab)
    draw_pancake(cx=15.0, cy=7.6, rx=6.0, ry=3.1, browned_shift=1)
    put(img, 13, 7, YL[5])
    put(img, 15, 7, OR[4])
    put(img, 16, 8, FW[2])
    put(img, 14, 8, FW[2])

    # 4. Signature detail: One pale curled edge overhanging the front rock face of the slab!
    # Placed at x=12..19, y=10..14 draping and curling forward/upward over the dark charcoal front face (y=11..13)
    # Dark cast shadow directly under the overhanging curl onto the charcoal front face & ground
    hline(img, 12, 19, 13, KU[0])
    hline(img, 13, 19, 14, AS[0])
    put(img, 20, 12, KU[0])
    put(img, 20, 13, KU[0])

    # Overhanging flap descending from front pancake (y=10..11) and curling up into a pale lip (y=12..13)
    # Outline around the overhanging curl (dark toasted batter ramp FW[0] / CR[1])
    hline(img, 13, 18, 13, FW[0])
    put(img, 12, 12, FW[0])
    put(img, 19, 12, FW[0])
    put(img, 11, 11, FW[1])
    put(img, 19, 11, FW[0])

    # Golden dip just before the edge curls up (creased fold at y=10)
    hline(img, 12, 18, 10, OR[3])
    put(img, 13, 10, FW[3])
    put(img, 17, 10, FW[3])

    # Pale underside / curled batter lip catching top-left light prominently against charcoal slab
    hline(img, 12, 17, 11, CR[6])
    put(img, 18, 11, CR[5])
    hline(img, 13, 16, 12, CR[5])
    hline(img, 17, 18, 12, CR[4])
    # Tiny curl-tip highlight at left-front of overhang
    put(img, 13, 11, PAL["white"][6])
    put(img, 14, 11, CR[6])

    return img


def draw_tripod_stowed() -> Image.Image:
    """
    fa-camp-tripod-stowed (32x16):
    Three stout black iron legs lie folded together on the ground,
    joined by a broad ring at one end with the pot hook tucked across the front.
    Strict 3/4 top-down perspective.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    KU = PAL["kuro"]     # 0..7: forged black iron ramp
    ST = PAL["steel"]    # 0..6: worn iron specular highlights
    AS = PAL["asphalt"]  # 0..5: ground contact shadow
    IB = PAL["ibushi"]   # 0..7: warm forged iron midtones

    # 1. Soft opaque contact shadow on the ground beneath bundled legs, ring, and hook
    hline(img, 2, 29, 13, AS[0])
    hline(img, 4, 26, 14, KU[0])
    hline(img, 10, 21, 15, AS[0])
    hline(img, 2, 8, 12, AS[0])

    # 2. Three stout forged black iron legs lying folded together horizontally (x=6..30, y=2..12)
    # Arranged as a 3D bundle in 3/4 top-down view:
    # - Far/back leg: y=3..6, x=7..29 (tapering to iron spike tip at x=29)
    # - Top/middle stout leg (resting slightly higher on bundle): y=5..8, x=6..30
    # - Near/front leg: y=8..11, x=7..29

    # Back leg (y=3..6, x=7..29)
    hline(img, 7, 27, 2, KU[0])          # far dark outline
    hline(img, 7, 26, 3, KU[4])          # top plane lit
    hline(img, 10, 20, 3, KU[5])         # forged glint
    hline(img, 7, 27, 4, KU[2])          # front bevel of back leg
    put(img, 27, 3, KU[3])
    put(img, 28, 3, KU[1])
    put(img, 28, 4, KU[0])
    put(img, 29, 4, KU[0])               # tapered spike point

    # Middle/upper leg (stout iron rod overlapping from x=6..30, y=5..8)
    hline(img, 6, 28, 5, KU[0])          # dark crease/outline separating back & middle leg
    hline(img, 7, 27, 6, KU[5])          # bright top plane (catches top-left light)
    hline(img, 9, 17, 6, ST[4])          # crisp metallic sheen on top-left
    hline(img, 7, 28, 7, KU[2])          # vertical front face of middle leg
    hline(img, 7, 28, 8, KU[0])          # bottom shadow crease of middle leg
    # Tapered forged foot tip at right (x=28..30)
    put(img, 28, 6, KU[4])
    put(img, 29, 6, KU[2])
    put(img, 29, 7, KU[1])
    put(img, 30, 7, KU[0])

    # Near/front stout leg (x=6..29, y=8..12)
    hline(img, 7, 26, 9, KU[4])          # top plane of near leg
    hline(img, 9, 15, 9, KU[5])          # top-left highlight
    hline(img, 7, 27, 10, KU[2])         # stout front face (2px tall for unmistakable 3/4 depth)
    hline(img, 7, 26, 11, KU[1])         # lower shaded front face
    hline(img, 7, 26, 12, KU[0])         # bottom outline
    # Tapered forged spike foot on near leg (x=27..29)
    put(img, 27, 9, KU[3])
    put(img, 28, 10, KU[2])
    put(img, 27, 11, KU[0])
    put(img, 28, 11, KU[0])
    put(img, 29, 10, KU[0])

    # Forged eye-loops where the three legs hinge onto the ring at left (x=6..8)
    for ly in (3, 6, 9):
        put(img, 7, ly, ST[4])
        put(img, 8, ly, KU[5])
        put(img, 7, ly + 1, KU[1])

    # 3. Broad heavy forged iron ring at the left end joining all three legs (x=1..8, y=2..12)
    # Drawn in 3/4 view as a thick tilted elliptical iron collar/ring around the leg eyes
    ring_outer = [
        (3, 2), (4, 2), (5, 2), (6, 2),
        (2, 3), (7, 3),
        (1, 4), (8, 4),
        (1, 5), (8, 5),
        (1, 6), (8, 6),
        (1, 7), (8, 7),
        (1, 8), (8, 8),
        (1, 9), (8, 9),
        (2, 10), (7, 10),
        (2, 11), (3, 11), (6, 11), (7, 11),
        (3, 12), (4, 12), (5, 12), (6, 12),
    ]
    # Fill thick broad ring body first
    ring_spans = {
        2: (3, 6),
        3: (2, 7),
        4: (1, 8),
        5: (1, 8),
        6: (1, 8),
        7: (1, 8),
        8: (1, 8),
        9: (1, 8),
        10: (2, 7),
        11: (2, 7),
        12: (3, 6),
    }
    for y, (x0, x1) in ring_spans.items():
        for x in range(x0, x1 + 1):
            put(img, x, y, KU[2])

    # Carve inner hole of the broad ring (x=4..5, y=5..8) showing shadow & leg ends passing in
    for y in range(5, 9):
        for x in range(4, 6):
            put(img, x, y, AS[0] if x == 4 else KU[1])
    put(img, 4, 4, KU[0])
    put(img, 5, 4, KU[0])
    put(img, 4, 9, KU[0])
    put(img, 5, 9, KU[0])

    # Apply outer & inner bevel shading on the broad iron ring (top-left bright, bottom-right dark)
    for x, y in ring_outer:
        put(img, x, y, KU[0])

    # Thick top/front bright metallic face of the broad ring
    RingHighlights = [
        (3, 3, ST[5]), (4, 3, ST[5]), (5, 3, ST[4]), (6, 3, KU[4]),
        (2, 4, ST[5]), (3, 4, ST[4]), (6, 4, KU[4]), (7, 4, KU[3]),
        (2, 5, ST[5]), (3, 5, KU[4]), (6, 5, KU[4]), (7, 5, KU[2]),
        (2, 6, ST[4]), (3, 6, KU[3]), (6, 6, ST[4]), (7, 6, KU[3]),
        (2, 7, KU[4]), (3, 7, KU[2]), (6, 7, ST[4]), (7, 7, KU[2]),
        (2, 8, KU[3]), (3, 8, KU[2]), (6, 8, KU[4]), (7, 8, KU[2]),
        (2, 9, KU[2]), (3, 9, KU[3]), (4, 10, KU[4]), (5, 10, KU[3]), (6, 9, KU[3]), (7, 9, KU[1]),
        (3, 10, KU[2]), (6, 10, KU[2]),
        (3, 11, KU[1]), (4, 11, KU[1]), (5, 11, KU[1]), (6, 11, KU[1]),
    ]
    for x, y, col in RingHighlights:
        put(img, x, y, col)

    # 4. Short chain link + forged iron S/J pot hook tucked diagonally across the front!
    # Connects from the bottom-front of the broad ring (x=6..9, y=9..11) across the front leg
    # out to a prominent curved pot-hook bill resting in front at x=10..21, y=9..14.

    # Chain link 1 & 2 emerging from the broad ring across the front
    chain_pixels = [
        # Link 1 at x=7..10, y=9..11
        (7, 10, KU[0]), (8, 9, KU[0]), (9, 9, KU[0]),
        (8, 10, ST[5]), (9, 10, ST[4]), (10, 10, KU[3]),
        (8, 11, KU[1]), (9, 11, KU[0]), (10, 11, KU[0]),
        # Link 2 at x=10..13, y=10..12
        (11, 10, KU[0]), (12, 10, KU[0]),
        (11, 11, ST[5]), (12, 11, ST[4]), (13, 11, KU[3]),
        (11, 12, KU[0]), (12, 12, KU[1]), (13, 12, KU[0]),
    ]
    for x, y, col in chain_pixels:
        put(img, x, y, col)

    # Stout forged pot hook tucked across the front of the legs (x=13..22, y=8..14)
    # Shank runs x=13..18 at y=11..12, then curves strongly up & back into an open J-hook bill at x=18..22, y=8..14
    hook_outline = [
        (13, 10), (14, 10), (15, 10), (16, 10), (17, 10),
        (13, 13), (14, 13), (15, 13), (16, 13), (17, 14),
        (18, 14), (19, 14), (20, 14), (21, 13), (22, 12), (22, 11), (22, 10),
        (21, 8), (20, 8), (19, 8), (18, 9),
        # Inner throat of hook
        (18, 11), (19, 11),
    ]
    for x, y in hook_outline:
        put(img, x, y, KU[0])

    # Hook shank & curved bill metallic body (brighter steel/ibushi ramp so it pops clearly against dark legs)
    hook_body = [
        # Straight shank across front face
        (13, 11, ST[5]), (14, 11, ST[6]), (15, 11, ST[5]), (16, 11, ST[5]), (17, 11, ST[4]),
        (14, 12, IB[4]), (15, 12, IB[4]), (16, 12, IB[3]), (17, 12, IB[3]),
        # Bottom bend of hook
        (17, 13, IB[3]), (18, 13, ST[4]), (19, 13, ST[5]), (20, 13, IB[4]),
        (18, 12, ST[5]), (19, 12, ST[6]), (20, 12, ST[5]), (21, 12, IB[4]),
        # Rising outer curve of hook
        (20, 11, ST[5]), (21, 11, ST[4]),
        (20, 10, ST[6]), (21, 10, IB[4]),
        # Recurved upturned hook tip (tucked over the front leg at x=19..21, y=9)
        (19, 9, ST[6]), (20, 9, ST[5]), (21, 9, KU[3]),
        (18, 10, ST[5]),
    ]
    for x, y, col in hook_body:
        put(img, x, y, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-bark-dipper-bin": (32, 32, draw_bark_dipper_bin),
        "fa-camp-pancake-slab": (32, 16, draw_pancake_slab),
        "fa-camp-tripod-stowed": (32, 16, draw_tripod_stowed),
    }

    for sprite_id, (w, h, builder) in sprites.items():
        img = builder()
        if img.size != (w, h):
            raise ValueError(f"{sprite_id}: expected size {(w, h)}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()