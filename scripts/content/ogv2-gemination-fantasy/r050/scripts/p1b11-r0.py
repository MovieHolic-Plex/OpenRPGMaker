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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def put_if_empty(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if img.getpixel((x, y))[3] == 0:
            img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_magicians_knotted_sheet() -> Image.Image:
    """32x16 px: Three broad silk squares in red, yellow and blue knotted corner to corner,
    making a zigzag with pinched waists and a fan-shaped end in 3/4 top-down view."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    yel = PAL["yellow"]
    blu = PAL["blue"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    # --- 1. RED BROAD SILK SQUARE (x=1..10, angling UP-RIGHT into high Knot 1 at x=10..12, y=4..7) ---
    red_spans = {
        1: (8, 10),
        2: (6, 11),
        3: (4, 12),
        4: (3, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 12),
        8: (3, 10),
        9: (4, 9),
        10: (4, 7),
    }
    for x, (yt, yb) in red_spans.items():
        # Soft contact shadow beneath front hem
        put_if_empty(img, x, yb + 1, sh0 if 4 <= x <= 8 else sh1)
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 1:
                col = red[0]
            elif y == yb - 1:
                # 3/4 front draped thickness hem
                col = red[1]
            elif y == yb - 2 and 4 <= x <= 7:
                col = red[2]
            else:
                # Broad billowing top plane with top-left light & diagonal gather folds
                col = red[4] if (y - yt) <= 2 else red[3]
            put(img, x, y, col)

    # Diagonal silk sheen ridges & tension fold gathering into Knot 1
    for x, y in [(2, 7), (3, 6), (4, 5), (5, 4), (6, 4), (7, 4), (8, 5), (9, 5)]:
        put(img, x, y, red[5])
    for x, y in [(4, 8), (5, 8), (6, 7), (7, 7), (8, 6), (9, 6)]:
        put(img, x, y, red[2])
    for x, y in [(4, 9), (5, 9), (6, 8), (7, 8)]:
        put(img, x, y, red[4])
    put(img, 5, 3, red[5])
    put(img, 6, 3, red[5])
    put(img, 2, 8, red[4])

    # --- 2. YELLOW BROAD SILK SQUARE (x=12..20, angling DOWN-RIGHT into low Knot 2 at x=20..22, y=8..11) ---
    yel_spans = {
        12: (5, 8),
        13: (4, 10),
        14: (3, 12),
        15: (3, 13),
        16: (3, 14),
        17: (4, 14),
        18: (5, 13),
        19: (7, 12),
        20: (8, 11),
    }
    for x, (yt, yb) in yel_spans.items():
        if yb + 1 < 16:
            put_if_empty(img, x, yb + 1, sh0 if 14 <= x <= 18 else sh1)
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                col = yel[0]
            elif y == yb - 1:
                col = yel[1]
            elif y == yb - 2 and 14 <= x <= 18:
                col = yel[2]
            else:
                col = yel[4] if (y - yt) <= 3 else yel[3]
            put(img, x, y, col)

    # Diagonal silk highlights & fold valley stretching from Knot 1 down-right to Knot 2
    for x, y in [(13, 5), (14, 5), (15, 5), (16, 6), (17, 7), (18, 8), (19, 9)]:
        put(img, x, y, yel[5])
    for x, y in [(14, 4), (15, 4), (16, 5)]:
        put(img, x, y, yel[5])
    for x, y in [(13, 7), (14, 8), (15, 8), (16, 9), (17, 9), (18, 10), (19, 10)]:
        put(img, x, y, yel[2])
    for x, y in [(14, 9), (15, 10), (16, 10), (17, 11)]:
        put(img, x, y, yel[4])

    # --- 3. BLUE BROAD SILK SQUARE WITH FAN-SHAPED END (x=22..30, flaring UP-RIGHT into 4 pleats) ---
    blu_spans = {
        22: (7, 10),
        23: (5, 11),
        24: (4, 11),
        25: (3, 12),
        26: (2, 12),
        27: (1, 13),
    }
    for x, (yt, yb) in blu_spans.items():
        put_if_empty(img, x, yb + 1, sh0 if 24 <= x <= 27 else sh1)
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                col = blu[0]
            elif y == yb - 1:
                col = blu[1]
            elif y == yb - 2 and x >= 25:
                col = blu[2]
            else:
                col = blu[4] if (y - yt) <= 2 else blu[3]
            put(img, x, y, col)

    # Scalloped 4-pleat fan end across x=28..30 (notches at y=3, y=6, y=9)
    # Pleat 1 (top fan lobe: y=1..3 at x=28, tip y=1..2 at x=29)
    put(img, 28, 1, blu[0])
    put(img, 28, 2, blu[5])
    put(img, 28, 3, blu[1])
    put(img, 29, 1, blu[0])
    put(img, 29, 2, blu[0])
    # Notch between Pleat 1 & 2 at (29, 3) left transparent; (28, 3) is dark fold crease
    put(img, 28, 3, blu[0])

    # Pleat 2 (upper-mid fan lobe: y=4..6, tip reaches x=30 at y=4..5)
    draw.rectangle([28, 4, 29, 5], fill=blu[4])
    put(img, 28, 4, blu[5])
    put(img, 29, 4, blu[5])
    put(img, 30, 3, blu[0])
    put(img, 30, 4, blu[0])
    put(img, 30, 5, blu[0])
    put(img, 29, 5, blu[3])
    put(img, 28, 6, blu[1])
    put(img, 29, 6, blu[0])  # Notch indent before x=30

    # Pleat 3 (lower-mid fan lobe: y=7..9, tip reaches x=30 at y=7..8)
    put(img, 28, 7, blu[5])
    put(img, 29, 7, blu[4])
    put(img, 30, 7, blu[0])
    put(img, 28, 8, blu[3])
    put(img, 29, 8, blu[3])
    put(img, 30, 8, blu[0])
    put(img, 28, 9, blu[1])
    put(img, 29, 9, blu[0])  # Notch indent before x=30

    # Pleat 4 (bottom fan lobe with 3/4 front thickness: y=10..13 at x=28..29)
    put(img, 28, 10, blu[4])
    put(img, 29, 10, blu[0])
    put(img, 28, 11, blu[3])
    put(img, 29, 11, blu[2])
    put(img, 30, 11, blu[0])
    put(img, 28, 12, blu[1])
    put(img, 29, 12, blu[0])
    put(img, 28, 13, blu[0])
    put_if_empty(img, 28, 14, sh1)
    put_if_empty(img, 29, 13, sh1)

    # Radiating fan ridges (bright crests & deep pleat troughs converging to Knot 2 at x=22, y=8)
    # Crest 1 -> top lobe
    for x, y in [(23, 6), (24, 5), (25, 4), (26, 3), (27, 2)]:
        put(img, x, y, blu[5])
    # Valley 1 -> notch y=3
    for x, y in [(24, 6), (25, 5), (26, 4), (27, 3)]:
        put(img, x, y, blu[2])
    # Crest 2 -> upper-mid lobe
    for x, y in [(23, 7), (24, 7), (25, 6), (26, 5), (27, 5)]:
        put(img, x, y, blu[5])
    # Valley 2 -> notch y=6
    for x, y in [(23, 8), (24, 8), (25, 7), (26, 7), (27, 6)]:
        put(img, x, y, blu[1])
    # Crest 3 -> lower-mid lobe
    for x, y in [(24, 9), (25, 8), (26, 8), (27, 7)]:
        put(img, x, y, blu[4])
    put(img, 27, 8, blu[4])
    # Valley 3 -> notch y=9
    for x, y in [(24, 10), (25, 9), (26, 9), (27, 9)]:
        put(img, x, y, blu[1])
    # Crest 4 -> bottom lobe
    for x, y in [(25, 10), (26, 10), (27, 10)]:
        put(img, x, y, blu[4])

    # --- 4. KNOT 1 (PINCHED WAIST 1 at x=10..12, y=3..8) ---
    # Intertwined red & yellow overhand knot bulb
    put(img, 10, 4, red[0])
    put(img, 10, 5, red[5])
    put(img, 10, 6, red[3])
    put(img, 10, 7, red[0])

    put(img, 11, 3, red[0])
    put(img, 11, 4, red[5])
    put(img, 11, 5, red[3])
    put(img, 11, 6, yel[0])  # Twist crease between red & yellow
    put(img, 11, 7, yel[4])
    put(img, 11, 8, yel[0])
    put_if_empty(img, 11, 9, sh1)

    put(img, 12, 4, yel[0])
    put(img, 12, 5, yel[5])
    put(img, 12, 6, yel[3])
    put(img, 12, 7, yel[1])
    put(img, 12, 8, yel[0])
    put_if_empty(img, 12, 9, sh1)

    # --- 5. KNOT 2 (PINCHED WAIST 2 at x=20..22, y=7..12) ---
    # Intertwined yellow & blue overhand knot bulb
    put(img, 20, 8, yel[0])
    put(img, 20, 9, yel[5])
    put(img, 20, 10, yel[3])
    put(img, 20, 11, yel[0])
    put_if_empty(img, 20, 12, sh1)

    put(img, 21, 7, blu[0])
    put(img, 21, 8, yel[5])
    put(img, 21, 9, yel[0])  # Twist crease between yellow & blue
    put(img, 21, 10, blu[4])
    put(img, 21, 11, blu[1])
    put(img, 21, 12, blu[0])
    put_if_empty(img, 21, 13, sh1)

    put(img, 22, 7, blu[0])
    put(img, 22, 8, blu[5])
    put(img, 22, 9, blu[3])
    put(img, 22, 10, blu[0])
    put_if_empty(img, 22, 11, sh1)

    return img


def draw_sleeping_volcano_teapot() -> Image.Image:
    """32x32 px: A cone-shaped charcoal teapot stands on a broad base, with a crater-red
    recessed lid, an upward basalt spout and a thick orange loop handle in 3/4 top-down view."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    ibushi = PAL["ibushi"]
    red = PAL["red"]
    org = PAL["orange"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    cx = 15.5

    # --- 1. SOFT CONTACT SHADOW UNDER BROAD BASE ---
    for y in range(23, 31):
        for x in range(3, 29):
            dx = (x - 16.2) / 12.0
            dy = (y - 26.2) / 4.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, sh0 if d < 0.78 else sh1)

    # --- 2. BROAD STEPPED BASE (x=4..27, y=19..29) ---
    base_top_cy = 22.6
    base_bot_cy = 25.0
    base_rx = 11.6
    base_ry = 4.1

    base_mask = set()
    for y in range(18, 30):
        for x in range(3, 29):
            dx = (x - cx) / base_rx
            dy_top = (y - base_top_cy) / base_ry
            dy_bot = (y - base_bot_cy) / base_ry
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0
            in_mid = abs(dx) <= 1.0 and (base_top_cy <= y <= base_bot_cy)
            if in_top or in_bot or in_mid:
                base_mask.add((x, y))

    for (x, y) in base_mask:
        is_edge = any((x + ox, y + oy) not in base_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx = (x - cx) / base_rx
        dy_top = (y - base_top_cy) / base_ry
        in_top_plane = (dx * dx + dy_top * dy_top) <= 1.0
        on_top_rim = in_top_plane and (dx * dx + ((y + 1 - base_top_cy) / base_ry) ** 2 > 1.0)

        if is_edge:
            col = ibushi[0]
        elif in_top_plane and not on_top_rim:
            # 3/4 top shelf of the broad base
            if dx < -0.35:
                col = ibushi[5] if dy_top < 0.1 else ibushi[4]
            elif dx < 0.25:
                col = ibushi[4] if dy_top < 0.0 else ibushi[3]
            elif dx < 0.65:
                col = ibushi[2]
            else:
                col = ibushi[1]
        elif on_top_rim:
            # Crisp bevel highlight separating top shelf from vertical plinth wall
            if dx < -0.2:
                col = ibushi[5]
            elif dx < 0.35:
                col = ibushi[4]
            else:
                col = ibushi[2]
        else:
            # Vertical front wall of the broad base
            if dx < -0.78:
                col = ibushi[2]
            elif dx < -0.25:
                col = ibushi[3]
            elif dx < 0.30:
                col = ibushi[2]
            else:
                col = ibushi[1]
        put(img, x, y, col)

    # Subtle carved foot notches on the broad base front face for grounded detail
    for nx in [9, 15, 22]:
        put(img, nx, 27 + (1 if nx == 15 else 0), ibushi[0])
        put(img, nx + 1, 27 + (1 if nx == 15 else 0), ibushi[1])

    # --- 3. CONE-SHAPED CHARCOAL VOLCANO BODY (flaring from crater top rx=5.7 to bottom rx=9.4) ---
    top_cy = 7.4
    bot_cy = 22.3
    top_rx, top_ry = 5.7, 3.5
    bot_rx, bot_ry = 9.4, 3.4

    cone_mask = set()
    # Sample densely along cone axis t in [0, 1] to build exact 3D truncated cone union of ellipses
    steps = 60
    for y in range(3, 27):
        for x in range(5, 27):
            inside = False
            for s in range(steps + 1):
                t = s / steps
                cy_t = top_cy + t * (bot_cy - top_cy)
                # Slight organic volcano curve (steep near crater, flaring at skirt)
                rx_t = top_rx + (t ** 0.92) * (bot_rx - top_rx)
                ry_t = top_ry + t * (bot_ry - top_ry)
                dx = (x - cx) / rx_t
                dy = (y - cy_t) / ry_t
                if dx * dx + dy * dy <= 1.0:
                    inside = True
                    break
            if inside:
                cone_mask.add((x, y))

    # Add two tiny organic volcanic crag peaks on the upper crater rim
    cone_mask.add((12, 3))
    cone_mask.add((13, 3))
    cone_mask.add((18, 3))

    for (x, y) in cone_mask:
        is_edge = any((x + ox, y + oy) not in cone_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx_top = (x - cx) / top_rx
        dy_top = (y - top_cy) / top_ry
        in_crater_top = (dx_top * dx_top + dy_top * dy_top) <= 1.08

        if is_edge:
            col = kuro[0]
        elif in_crater_top:
            # Outer rocky charcoal volcano crater rim top plane
            if dx_top < -0.25 and dy_top < 0.35:
                col = kuro[6] if dy_top < -0.2 else kuro[5]
            elif dx_top < 0.35:
                col = kuro[4]
            else:
                col = kuro[3] if dy_top < 0.2 else kuro[2]
        else:
            # Conical charcoal wall shading with cooled-lava ribs
            t_approx = max(0.0, min(1.0, (y - top_cy) / (bot_cy - top_cy)))
            rx_here = top_rx + (t_approx ** 0.92) * (bot_rx - top_rx)
            u = (x - cx) / rx_here  # -1 (left) to +1 (right)

            # Radial lava-rib fluting wave across u
            rib = math.sin(u * 9.5 + 0.6)
            if u < -0.82:
                idx = 2
            elif u < -0.35:
                idx = 5 if (rib > 0.35 and t_approx < 0.78) else 4
            elif u < 0.15:
                idx = 4 if rib > 0.45 else 3
            elif u < 0.58:
                idx = 3 if rib > 0.55 else 2
            else:
                idx = 1

            # Specular charcoal-ceramic highlight streak along upper-left volcano slope
            if -0.62 <= u <= -0.44 and 0.18 <= t_approx <= 0.55:
                idx = 6
            col = kuro[idx]
        put(img, x, y, col)

    # --- 4. RECESSED CRATER WALL & CRATER-RED RECESSED LID ---
    # Inner crater opening centered at (15.5, 7.5), rx=4.3, ry=2.4
    crater_inner = set()
    for y in range(4, 11):
        for x in range(10, 22):
            dx = (x - cx) / 4.35
            dy = (y - 7.55) / 2.45
            if dx * dx + dy * dy <= 1.0:
                crater_inner.add((x, y))

    # Paint recessed inner charcoal crater wall first (visible above the sunken lid at y=5..6)
    for (x, y) in crater_inner:
        if x < cx - 0.5:
            # Back-left inner wall sits in shadow (facing down-right away from top-left light)
            put(img, x, y, kuro[1] if y <= 6 else kuro[0])
        else:
            # Back-right inner wall catches top-left light inside the recessed rim
            put(img, x, y, kuro[3] if y == 6 else kuro[2])

    # Sunken crater-red lid (shifted +0.85 px downward to y=8.4, clipped inside crater_inner)
    lid_pixels = set()
    for (x, y) in crater_inner:
        dx = (x - cx) / 4.05
        dy = (y - 8.35) / 2.15
        if dx * dx + dy * dy <= 1.0:
            lid_pixels.add((x, y))

    for (x, y) in lid_pixels:
        dx = (x - cx) / 4.05
        dy = (y - 8.35) / 2.15
        # Dark red recessed perimeter seam where lid sits inside the crater
        on_seam = (y - 1 >= 5 and (x, y - 1) in crater_inner and (x, y - 1) not in lid_pixels) or (
            (x, y + 1) not in crater_inner
        )
        if on_seam and dy < -0.35:
            col = red[0]
        elif dx * dx + dy * dy > 0.78:
            col = red[1] if dx > 0 else red[2]
        else:
            if dx < -0.15 and dy < 0.25:
                col = red[5] if (dx < -0.35 and dy < 0.0) else red[4]
            elif dx < 0.35:
                col = red[3]
            else:
                col = red[2]
        put(img, x, y, col)

    # Raised magma-drop lid knob in center of recessed red lid + tiny steam vent pinhole
    put(img, 15, 7, red[5])
    put(img, 16, 7, red[4])
    put(img, 15, 8, red[4])
    put(img, 16, 8, red[1])  # Knob underside shadow
    put(img, 14, 8, red[3])
    put(img, 18, 8, red[0])  # Tiny steam vent hole on recessed lid

    # Reinforce crisp front charcoal crater rim lip overlapping bottom of recessed lid
    for x in range(12, 20):
        for y in range(9, 12):
            if (x, y) not in crater_inner and (x, y - 1) in crater_inner:
                put(img, x, y, kuro[5] if x < 15 else (kuro[4] if x < 18 else kuro[3]))

    # --- 5. UPWARD BASALT SPOUT (left side, x=1..8, curving outward & steeply UPWARD to y=7..9) ---
    spout_pts = [
        (7.8, 18.2, 2.5),
        (6.4, 18.0, 2.3),
        (5.0, 17.2, 2.15),
        (3.9, 15.6, 2.0),
        (3.4, 13.6, 1.9),
        (3.3, 11.5, 1.8),
        (3.4, 9.6, 1.75),
        (3.5, 8.3, 1.75),
    ]
    spout_mask = set()
    for y in range(6, 22):
        for x in range(1, 10):
            for idx in range(len(spout_pts) - 1):
                x0, y0, r0 = spout_pts[idx]
                x1, y1, r1 = spout_pts[idx + 1]
                for sub in range(7):
                    t = sub / 6.0
                    px_c = x0 + t * (x1 - x0)
                    py_c = y0 + t * (y1 - y0)
                    pr = r0 + t * (r1 - r0)
                    if (x - px_c) ** 2 + (y - py_c) ** 2 <= pr * pr:
                        spout_mask.add((x, y))
                        break

    for (x, y) in spout_mask:
        # Blend cleanly into left flank of cone past x=7
        if x >= 8 and (x, y) in cone_mask:
            if x == 8 and 15 <= y <= 20:
                put(img, x, y, kuro[2] if y < 18 else kuro[1])
            continue
        is_edge = any((x + ox, y + oy) not in spout_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge and not (x >= 7 and (x + 1, y) in cone_mask):
            col = kuro[0]
        else:
            # Faceted basalt shading: bright left/outer ridge, dark inner/lower curve
            if x <= 3:
                col = kuro[5] if y <= 14 else kuro[4]
            elif x == 4:
                col = kuro[4] if y <= 15 else kuro[3]
            else:
                col = kuro[2] if y <= 17 else kuro[1]
        put(img, x, y, col)

    # Sculpted 3/4 angled top mouth of the upward basalt spout (x=2..5, y=7..9)
    for mx in range(2, 6):
        put(img, mx, 7, kuro[0])
    put(img, 1, 8, kuro[0])
    put(img, 2, 8, kuro[6])  # Lit basalt spout lip
    put(img, 3, 8, kuro[0])  # Hollow spout bore
    put(img, 4, 8, kuro[0])  # Hollow spout bore
    put(img, 5, 8, kuro[4])  # Right spout lip
    put(img, 6, 8, kuro[0])
    put(img, 2, 9, kuro[5])
    put(img, 3, 9, kuro[5])  # Front rim of spout opening
    put(img, 4, 9, kuro[4])
    put(img, 5, 9, kuro[2])

    # --- 6. THICK ORANGE LOOP HANDLE (right side, x=21..30, y=8..22) ---
    handle_pts = [
        (21.2, 11.2, 1.85),
        (23.2, 9.8, 1.95),
        (25.8, 9.6, 2.0),
        (28.0, 11.0, 2.0),
        (28.9, 13.5, 2.0),
        (28.8, 16.4, 2.0),
        (27.5, 19.0, 1.95),
        (25.2, 20.3, 1.9),
        (23.2, 20.2, 1.85),
    ]
    handle_mask = set()
    handle_center_y = {}
    for y in range(7, 24):
        for x in range(20, 31):
            best_d = 999.0
            best_cy = y
            best_cx = x
            for idx in range(len(handle_pts) - 1):
                x0, y0, r0 = handle_pts[idx]
                x1, y1, r1 = handle_pts[idx + 1]
                for sub in range(9):
                    t = sub / 8.0
                    px_c = x0 + t * (x1 - x0)
                    py_c = y0 + t * (y1 - y0)
                    pr = r0 + t * (r1 - r0)
                    d2 = (x - px_c) ** 2 + (y - py_c) ** 2
                    if d2 <= pr * pr and d2 < best_d:
                        best_d = d2
                        best_cy = py_c
                        best_cx = px_c
            if best_d < 999.0:
                # Clip inside cone body except cleanly mounted handle sockets at the right edge
                if (x, y) in cone_mask and (x - 2, y) in cone_mask:
                    continue
                handle_mask.add((x, y))
                handle_center_y[(x, y)] = (best_cx, best_cy)

    for (x, y) in handle_mask:
        is_edge = any((x + ox, y + oy) not in handle_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        hcx, hcy = handle_center_y[(x, y)]
        if is_edge:
            col = org[0]
        else:
            # 3/4 top-left tube lighting on thick orange handle
            rel_y = y - hcy
            rel_x = x - hcx
            light = -0.65 * rel_y - 0.55 * rel_x
            if y <= 10 and 23 <= x <= 26:
                col = org[5]  # Bright top-arch specular highlight
            elif light > 0.45:
                col = org[4]
            elif light > -0.15:
                col = org[3]
            elif light > -0.65:
                col = org[2]
            else:
                col = org[1]
        put(img, x, y, col)

    return img


def draw_pearl_button_concertina() -> Image.Image:
    """32x16 px: A concertina rests on two star-shaped blue end blocks with three broad
    gold bellows folds between them and raised pearl buttons facing forward in 3/4 top-down view."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    blu = PAL["blue"]
    yel = PAL["yellow"]
    wht = PAL["white"]
    crm = PAL["cream"]
    kin = PAL["kinari"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]
    sh2 = PAL["pavement"][1]

    # --- 1. SOFT CONTACT SHADOW ON SURFACE (y=13..14) ---
    # Under Left Star Block's two bottom star feet (x=2..4 and x=7..9) & Right Star Block's feet (x=22..24 and x=27..29)
    for fx in [2, 3, 4, 7, 8, 9, 22, 23, 24, 27, 28, 29]:
        put(img, fx, 14, sh0 if fx in (3, 8, 23, 28) else sh1)
    # Soft cast shadow beneath the suspended three broad gold bellows folds (x=10..21)
    for bx in range(10, 22):
        if bx not in (13, 18):
            put(img, bx, 13, sh1)
            if bx in (10, 11, 12, 15, 16, 19, 20):
                put(img, bx, 14, sh2)
        else:
            put(img, bx, 13, sh2)

    # --- 2. THREE BROAD GOLD BELLOWS FOLDS BETWEEN END BLOCKS (x=9..22, y=2..12) ---
    # Fold 1: x=9..12 (4px), Valley 1: x=13 (1px), Fold 2: x=14..17 (4px), Valley 2: x=18 (1px), Fold 3: x=19..22 (4px)
    fold_defs = [
        (9, 12),   # Fold 1
        (14, 17),  # Fold 2
        (19, 22),  # Fold 3
    ]

    for x0, x1 in fold_defs:
        for x in range(x0, x1 + 1):
            local = x - x0  # 0, 1, 2, 3 across each broad 4px fold
            # Top & bottom outline at y=2 and y=12
            put(img, x, 2, yel[0])
            put(img, x, 12, yel[0])

            # 3/4 TOP PLANE (y=3..6: 4px tall ~ 38% of bellows height, brightly lit accordion crown)
            for y in range(3, 7):
                if local == 0:
                    col = yel[5] if y <= 5 else yel[4]
                elif local == 1:
                    col = yel[5] if (y == 3 or y == 6) else yel[4]
                elif local == 2:
                    col = yel[4] if y == 6 else yel[3]
                else:
                    col = yel[2] if y < 6 else yel[3]
                put(img, x, y, col)

            # FRONT PLANE (y=7..11: 5px tall shaded vertical pleats below the y=6 3/4 ridge break)
            for y in range(7, 12):
                if local == 0:
                    col = yel[3] if y <= 9 else yel[2]
                elif local == 1:
                    col = yel[4] if y == 7 else (yel[3] if y <= 10 else yel[2])
                elif local == 2:
                    col = yel[2] if y <= 10 else yel[1]
                else:
                    col = yel[1]
                put(img, x, y, col)

    # Deep accordion pleat valleys at x=13 and x=18 (indented 1px at top y=3 and bottom y=11!)
    for vx in (13, 18):
        put(img, vx, 3, yel[0])
        put(img, vx, 4, yel[2])  # 3/4 top valley crease
        put(img, vx, 5, yel[1])
        put(img, vx, 6, yel[1])
        for y in range(7, 11):
            put(img, vx, y, yel[1] if y <= 8 else yel[0])
        put(img, vx, 11, yel[0])

    # --- 3. TWO STAR-SHAPED BLUE END BLOCKS (Left x=1..10, Right x=21..30, y=1..13) ---
    # 6-pointed star silhouette resting on two bottom star points, with 3px extruded 3/4 top plane!
    star_rows = {
        1: [(2, 3), (8, 9)],       # Tips of upper-left & upper-right star points (3D top bevel)
        2: [(2, 4), (7, 9)],       # Upper two star points with wide V-notch at x=5..6
        3: [(2, 9)],               # Upper body & 3/4 top V-trough
        4: [(3, 8)],               # Upper-side star valley indent!
        5: [(3, 8)],               # Upper-side star waist
        6: [(2, 9)],               # Flaring toward horizontal star points (3/4 top bevel on side points)
        7: [(1, 10)],              # Sharp left & right horizontal star points!
        8: [(1, 10)],              # Sharp left & right horizontal star points!
        9: [(2, 9)],               # Tapering below horizontal points
        10: [(3, 8)],              # Lower-side star valley indent!
        11: [(2, 9)],              # Flaring toward two bottom resting star feet
        12: [(2, 4), (7, 9)],      # Two bottom star legs with open arch at x=5..6
        13: [(2, 3), (8, 9)],      # Two resting star tips touching the ground
    }

    def draw_star_block(offset_x: int, mirror: bool) -> None:
        block_mask = set()
        for y, segs in star_rows.items():
            for s0, s1 in segs:
                for lx in range(s0, s1 + 1):
                    gx = (31 - lx) if mirror else (lx + offset_x)
                    block_mask.add((gx, y))

        # Min/max x of this block for left-to-right top-left lighting
        xs = [p[0] for p in block_mask]
        min_x, max_x = min(xs), max(xs)
        mid_x = 0.5 * (min_x + max_x)

        for (x, y) in block_mask:
            is_edge = any((x + ox, y + oy) not in block_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if is_edge:
                col = blu[0]
            else:
                # 3/4 TOP PLANE of the star block (y=2..4 on upper points & V-valley, plus y=7 upper bevel of side points)
                is_top_plane = (y <= 4) or (y == 7 and (x <= min_x + 1 or x >= max_x - 1))
                if is_top_plane:
                    col = blu[5] if x < mid_x else blu[4]
                elif y == 5:
                    # Crisp 3/4 front-top rim highlight separating top plane from front star face
                    col = blu[4] if x <= mid_x + 0.5 else blu[3]
                else:
                    # Forward-facing blue star front face (top-left lit, right/bottom shaded)
                    if x < mid_x - 0.5 and y <= 10:
                        col = blu[3]
                    elif x <= mid_x + 1.0 and y <= 9:
                        col = blu[3] if y <= 7 else blu[2]
                    else:
                        col = blu[2] if y <= 8 else blu[1]
            put(img, x, y, col)

        # --- 4. RAISED PEARL BUTTONS FACING FORWARD (3 gleaming 2x2 buttons per star face) ---
        # Placed cleanly inside the forward-facing star plate with zero touching & 1px raised cast shadow
        if not mirror:
            btn_origins = [(5, 5), (3, 8), (7, 8)]
        else:
            btn_origins = [(25, 5), (23, 8), (27, 8)]

        for bx, by in btn_origins:
            # 2x2 raised mother-of-pearl cap (top-left highlight, warm nacre, shaded lower-right rim)
            put(img, bx, by, wht[6])          # Bright pearl specular highlight (#fcfaf4)
            put(img, bx + 1, by, crm[5])      # Warm iridescent pearl (#f2e8c4)
            put(img, bx, by + 1, kin[4])      # Soft rosy pearl front (#ecd6c6)
            put(img, bx + 1, by + 1, wht[2])  # Shaded raised button cylinder side (#b4b0be)

            # Dark blue 1px socket/cast shadow directly beneath raised button (preserving outline)
            for sx in (bx, bx + 1):
                sy = by + 2
                if (sx, sy) in block_mask:
                    is_outline = any(
                        (sx + ox, sy + oy) not in block_mask for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    )
                    if not is_outline:
                        put(img, sx, sy, blu[1])

    # Draw Left Star Block (x=1..10) and Right Star Block (x=21..30)
    draw_star_block(0, mirror=False)
    draw_star_block(0, mirror=True)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-magicians-knotted-sheet", 32, 16, draw_magicians_knotted_sheet),
        ("fa-sleeping-volcano-teapot", 32, 32, draw_sleeping_volcano_teapot),
        ("fa-pearl-button-concertina", 32, 16, draw_pearl_button_concertina),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()